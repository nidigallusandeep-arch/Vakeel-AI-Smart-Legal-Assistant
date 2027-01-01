import time
import json
import uuid
import unittest
from types import SimpleNamespace as NS
from unittest.mock import patch
from workspace import Workspace

class MockGroq:
    def __init__(self,**kwargs):
        self.chat=NS(completions=NS(create=self.create))
    def create(self,**kwargs):
        prompt=kwargs["messages"][0]["content"]
        payload=json.loads(kwargs["messages"][-1]["content"])
        if "search query planner" in prompt:
            question=payload["current_question"]
            is_legal="BNS" in question
            return NS(choices=[NS(message=NS(content=json.dumps({"intent":"legal" if is_legal else "general","queries":["BNS"] if is_legal else []})))])
        if not kwargs["stream"]:
            draft=payload["draft"]
            data={"status":"pass","issues":[],"claims":[{"claim":"Test-only claim","sources":["S1"],"verdict":"supported"}] if "[S1]" in draft else []}
            return NS(choices=[NS(message=NS(content=json.dumps(data)))])
        def gen():
            for t in ["Test-only ","generated ","answer"+(" [S1]" if payload["retrieved_excerpts"] else "")]:
                time.sleep(.08)
                yield NS(choices=[NS(delta=NS(content=t))])
        return gen()

class WorkspaceTests(unittest.TestCase):
    def req(self,w,path,method="GET",body=None):
        return w.dispatch({"id":uuid.uuid4().hex,"path":path,"method":method,"body":body},server_key="test-only")
    def wait_done(self,w,cid,mid):
        saw_progress=False
        for _ in range(250):
            m=self.req(w,f"/api/chats/{cid}/progress/{mid}")["body"]
            if m["status"]!="generating":return m,saw_progress
            if m["content"]:saw_progress=True
            time.sleep(.02)
        self.fail("Generation did not finish")
    def test_workspace_and_stream(self):
        w=Workspace();other=Workspace()
        cid=self.req(w,"/api/chats","POST")["body"]["id"]
        self.assertEqual(self.req(other,f"/api/chats/{cid}")["status"],404)
        with patch("workspace.Groq",MockGroq):
            r=self.req(w,f"/api/chats/{cid}/generate","POST",{"question":"What is BNS?","model":"test","allow_general":True,"style":"Detailed explanation"})
            self.assertEqual(r["status"],200)
            m,progress=self.wait_done(w,cid,r["body"]["id"])
            self.assertFalse(progress)  # unreviewed tokens are intentionally hidden
            self.assertEqual(m["review_status"],"passed")
            self.assertEqual(m["status"],"done")
            self.assertEqual(m["answer_mode"],"source_linked")
            self.assertNotIn("[S99]",m["content"])
            self.assertIn("Bharatiya Nyaya Sanhita",m["sources"][0]["name"])
            out=self.req(w,f"/api/chats/{cid}/generate","POST",{"regenerate_id":m["id"],"model":"test","style":"Detailed explanation"})
            self.assertEqual(out["status"],200)
            m,_=self.wait_done(w,cid,out["body"]["id"])
            self.assertEqual(len(self.req(w,f"/api/chats/{cid}")["body"]["messages"]),2)
        self.assertEqual(self.req(w,f"/api/chats/{cid}","PATCH",{"title":"New title"})["status"],200)
        self.assertEqual(self.req(w,"/api/state")["body"]["chats"][0]["title"],"New title")
        self.assertEqual(self.req(w,f"/api/chats/{cid}","DELETE")["status"],200)
    def test_general_strict_and_private_consent(self):
        w=Workspace();cid=self.req(w,"/api/chats","POST")["body"]["id"]
        with patch("workspace.Groq",MockGroq):
            r=self.req(w,f"/api/chats/{cid}/generate","POST",{"question":"What is Python?","model":"test","allow_general":True})
            m,_=self.wait_done(w,cid,r["body"]["id"])
            self.assertEqual(m["answer_mode"],"general")
            self.assertEqual(m["sources"],[])
            self.assertNotIn("[S1]",m["content"])
            r=self.req(w,f"/api/chats/{cid}/generate","POST",{"question":"What is Python?","model":"test","allow_general":False})
            m,_=self.wait_done(w,cid,r["body"]["id"])
            self.assertIn("No supporting",m["content"])
            r=self.req(w,f"/api/chats/{cid}/generate","POST",{"question":"private","source_mode":"private","model":"test"})
            self.assertEqual(r["status"],400)
    def test_labour_route_blocks_simulated_cross_topic_answer(self):
        class IrrelevantGroq(MockGroq):
            def create(self,**kwargs):
                messages=kwargs["messages"]
                if "search query planner" in messages[0]["content"]:
                    return NS(choices=[NS(message=NS(content=json.dumps({"intent":"legal","queries":["unpaid salary termination"]})))])
                assert "EMPLOYMENT QUESTIONS ONLY" in messages[0]["content"]
                assert "BANKING / FINANCIAL" not in messages[0]["content"]
                assert "UPDATE-CYBER" not in messages[1]["content"]
                return iter([NS(choices=[NS(delta=NS(content="Test-only irrelevant OTP refund [S1]"))])])
        w=Workspace()
        cid=self.req(w,"/api/chats","POST")["body"]["id"]
        with patch("workspace.Groq",IrrelevantGroq):
            r=self.req(w,f"/api/chats/{cid}/generate","POST",
                       {"question":"My employer has not paid my salary and terminated me without notice.",
                        "model":"test","allow_general":True})
            self.assertEqual(r["status"],200)
            m,_=self.wait_done(w,cid,r["body"]["id"])
            self.assertEqual(m["status"],"done")
            self.assertIn("discarded",m["content"])
            self.assertNotIn("OTP",m["content"])
            self.assertEqual(m["answer_mode"],"reference_only")
            self.assertTrue(m["sources"])
            self.assertTrue(all(x["id"].startswith("R") for x in m["sources"]))
    def test_route_bounds(self):
        w=Workspace()
        self.assertEqual(self.req(w,"https://example.com/api/state")["status"],403)
        self.assertEqual(self.req(w,"/api/transcribe","POST",{"data":"abcd","consent":False})["status"],400)
        self.assertEqual(self.req(w,"/api/library","POST")["status"],400)

if __name__=="__main__":unittest.main()
