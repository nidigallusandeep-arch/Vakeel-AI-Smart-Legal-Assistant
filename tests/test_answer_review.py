"""Test-only provider substitutes exercise the actual bounded LangGraph."""
import json
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch
import time
import unittest
import uuid

from rag_core import BM25Index, load_public, retrieve
from answer_review import requires_review, rule_issues, review_answer
from workspace import Workspace

ROOT=Path(__file__).resolve().parents[1]
Q=("I worked at a private company for three years. My employer terminated me without notice "
   "and did not pay my salary. What remedies can I claim?")
BAD="The claims authority may award interest if oppressive [S1]."
GOOD="Under the retrieved wage payment provision, statutory wages are generally due within two working days at dismissal, subject to applicable exceptions [S1]."
PASS=json.dumps({"status":"pass","issues":[],"claims":[{"claim":"Conditional wage payment rule","sources":["S1"],"verdict":"conditional"}]})
REVISE=json.dumps({"status":"revise","issues":["Qualify employment eligibility and avoid guarantees."],
                   "claims":[{"claim":"Eligibility","sources":[],"verdict":"unsupported"}]})

class MockClient:
    def __init__(self, replies):
        self.replies=list(replies);self.calls=[]
        self.chat=NS(completions=NS(create=self.create))
    def create(self,**kwargs):
        self.calls.append(kwargs)
        if not self.replies:raise AssertionError("Too many provider calls")
        out=self.replies.pop(0)
        if isinstance(out,Exception):raise out
        return NS(choices=[NS(message=NS(content=out))])

class ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ix=BM25Index(load_public(ROOT/"data"/"Vakeel_AI_Lightweight_RAG_Dataset.zip"))
        cls.rows=retrieve(ix,Q)
    def run_review(self,client,draft=GOOD,**kwargs):
        return review_answer(client,"openai/gpt-oss-120b",Q,self.rows,"English","Simple","",draft,**kwargs)
    def test_scope(self):
        self.assertTrue(requires_review(Q))
        self.assertTrue(requires_review("Where can I file a complaint?",Q))
        self.assertTrue(requires_review("What is BNS?",Q))
        self.assertTrue(requires_review("What is Python?"))
        self.assertFalse(requires_review(" "))
    def test_pass(self):
        client=MockClient([PASS])
        out=self.run_review(client)
        self.assertEqual(out.status,"passed")
        self.assertEqual(out.review_calls,1)
        self.assertEqual(out.revision_calls,0)
        self.assertEqual(out.text,GOOD)
        self.assertFalse(client.calls[0]["stream"])
    def test_local_guard_known_errors(self):
        examples=[
            BAD,
            "You are a qualifying worker (you have 3 years continuous service) [S2].",
            "The claim must be made within three years [S3].",
            "The wages must be paid within two working days [S1].",
            "After filing the wage claim, approach the Industrial Tribunal [S4].",
            "An OTP refund applies [S1].",
            "Claim [S999].",
        ]
        for draft in examples:
            with self.subTest(draft=draft):
                self.assertTrue(rule_issues(draft,Q,"",self.rows,"English"))
        self.assertFalse(rule_issues(GOOD,Q,"",self.rows,"English"))
    def test_rule_revision_once(self):
        client=MockClient([GOOD,PASS])
        out=self.run_review(client,BAD)
        self.assertEqual(out.status,"revised")
        self.assertEqual(out.text,GOOD)
        self.assertEqual((out.review_calls,out.revision_calls),(1,1))
        self.assertEqual(len(client.calls),2)
    def test_model_revision_rechecked(self):
        client=MockClient([REVISE,GOOD,PASS])
        out=self.run_review(client)
        self.assertEqual(out.status,"revised")
        self.assertEqual((out.review_calls,out.revision_calls),(2,1))
        self.assertEqual(len(client.calls),3)
    def test_second_review_fails_closed(self):
        client=MockClient([REVISE,GOOD,REVISE])
        out=self.run_review(client)
        self.assertEqual(out.status,"withheld")
        self.assertNotIn(GOOD,out.text)
        self.assertEqual(len(client.calls),3)
    def test_provider_failure_no_leak(self):
        for reply in ["not JSON",RuntimeError("secret-error"),json.dumps({"status":"pass","issues":[],"claims":[]})]:
            with self.subTest(reply=reply):
                out=self.run_review(MockClient([reply]))
                self.assertNotEqual(out.status,"passed")
                self.assertNotIn(GOOD,out.text)
                self.assertNotIn("secret-error",out.text)
    def test_review_coverage_mismatch(self):
        bogus=json.dumps({"status":"pass","issues":[],"claims":[{"claim":"wrong source","sources":["S2"],"verdict":"supported"}]})
        client=MockClient([bogus,GOOD,PASS])
        self.assertEqual(self.run_review(client).status,"revised")
    def test_stop_before_start(self):
        client=MockClient([])
        out=self.run_review(client,should_stop=lambda:True)
        self.assertEqual(out.status,"stopped")
        self.assertEqual(out.text,"")
        self.assertEqual(len(client.calls),0)
    def test_no_sources_fail_closed(self):
        out=review_answer(MockClient([]),"test",Q,[],"English","Simple","",GOOD,allow_general=False)
        self.assertEqual(out.status,"withheld")
        self.assertNotIn(GOOD,out.text)
    def test_workspace_protected_draft_never_streams(self):
        class Provider(MockClient):
            def __init__(self,**kwargs):
                super().__init__([PASS])
            def create(self,**kwargs):
                if "search query planner" in kwargs["messages"][0]["content"]:
                    return NS(choices=[NS(message=NS(content=json.dumps({"intent":"legal","queries":["unpaid salary termination"]})))])
                if kwargs["stream"]:
                    def gen():
                        for token in [GOOD[:20],GOOD[20:]]:
                            time.sleep(.06)
                            yield NS(choices=[NS(delta=NS(content=token))])
                    return gen()
                # Ensure the draft remains hidden during a real review phase.
                time.sleep(.1)
                return super().create(**kwargs)
        w=Workspace()
        def req(path,method="GET",body=None):
            return w.dispatch({"id":uuid.uuid4().hex,"path":path,"method":method,"body":body},server_key="test-only")
        cid=req("/api/chats","POST")["body"]["id"]
        saw_review=False
        with patch("workspace.Groq",Provider):
            result=req(f"/api/chats/{cid}/generate","POST",{"question":Q,"model":"test"})
            self.assertEqual(result["status"],200)
            mid=result["body"]["id"]
            for _ in range(300):
                m=req(f"/api/chats/{cid}/progress/{mid}")["body"]
                if m["status"]!="generating":
                    self.assertEqual(m["status"],"done")
                    self.assertEqual(m["review_status"],"passed")
                    self.assertEqual(m["content"],GOOD)
                    break
                # Publication can happen just before finally flips status; only
                # a published review result is allowed at that moment.
                if not m.get("review_status"):
                    self.assertEqual(m["content"],"")
                if "Checking legal claims" in m.get("phase",""):saw_review=True
                time.sleep(.02)
            else:self.fail("Protected review did not finish")
        self.assertTrue(saw_review)

if __name__=="__main__":unittest.main()
