"""Real corpus and mock-only performance/accuracy regression checks."""
import json
import time
import unittest
import uuid
from dataclasses import replace
from unittest.mock import patch

import httpx
from gemini_core import GeminiClient, DEFAULT_MODEL
from source_definitions import definition_answer, eligible
from workspace import Workspace, public_index, quick_general_eligible
from question_router import local_plan
from test_gemini import output, sse, delta, completed, KEY, messages

class FastWorkspaceTests(unittest.TestCase):
    def turn(self, q, handler=None, **options):
        w=Workspace()
        def req(path,method="GET",body=None):
            return w.dispatch({"id":uuid.uuid4().hex,"path":path,"method":method,"body":body},gemini_key=KEY if handler else "")
        def delegate(key,**kw):
            if handler is None: raise AssertionError("Expected no provider request")
            return GeminiClient(key,transport=httpx.MockTransport(handler),**kw)
        with patch("workspace.GeminiClient",side_effect=delegate):
            cid=req("/api/chats","POST")["body"]["id"]
            r=req(f"/api/chats/{cid}/generate","POST",{"question":q,"provider":"gemini",**options})
            self.assertEqual(r["status"],200,r)
            for _ in range(400):
                msg=req(f"/api/chats/{cid}/progress/{r['body']['id']}")["body"]
                if msg["status"]!="generating":return msg
                time.sleep(.01)
            self.fail("Worker did not finish")
    def test_exact_education_no_key_or_model(self):
        m=self.turn("What is the Right to Education in India?")
        self.assertEqual(m["status"],"done")
        self.assertEqual(m["metrics"]["provider_requests"],0)
        self.assertEqual(m["review_status"],"source_definition")
        self.assertIn("6 to 14",m["content"])
        self.assertEqual(m["sources"][0]["page"],42)
        self.assertIn("21A",m["sources"][0]["text"])
    def test_education_actual_evidence_not_heading_and_no_case_decision(self):
        rows=public_index().passages
        q="What is Article 21A?"
        p=next(p for p in rows if p.source_id=="VKL-001" and p.page==42 and "compulsory education" in p.text)
        self.assertIsNone(definition_answer([replace(p,text="21A. Right to education.")],q,"",{}))
        self.assertIsNone(definition_answer([replace(p,private=True)],q,"",{}))
        self.assertFalse(eligible("Can my child get admission under Article 21A?","",{}))
        self.assertFalse(eligible(q,"",{"generation_mode":"advanced"}))
        te,_=definition_answer(rows,q,"",{"language":"Telugu"})
        self.assertIn("ఉచిత",te)
    def test_single_request_general(self):
        calls=[]
        def handler(request):
            payload=json.loads(request.content);calls.append(payload)
            self.assertTrue(payload["stream"])
            self.assertEqual(payload["model"],DEFAULT_MODEL)
            return httpx.Response(200,text=sse(delta("Python is a programming language."),completed()))
        m=self.turn("What is Python?",handler)
        self.assertEqual(m["content"],"Python is a programming language.")
        self.assertEqual(m["review_status"],"local_check")
        self.assertEqual(len(calls),1)
        self.assertEqual(m["metrics"]["provider_requests"],1)
        self.assertIsInstance(m["metrics"]["first_text_ms"],int)
        self.assertIn("not independently verified",m["notice"])
    def test_general_route_does_not_accept_generated_legal_claim(self):
        calls=[]
        def handler(request):
            payload=json.loads(request.content);calls.append(payload)
            if payload["stream"]:
                return httpx.Response(200,text=sse(delta("Python is a law and legal rights are governed by it."),completed()))
            raise httpx.ReadTimeout("private error should not leak")
        m=self.turn("What is Python?",handler)
        self.assertEqual(len(calls),2)
        self.assertEqual(m["review_status"],"withheld")
        self.assertNotIn("Python is a law",m["content"])
        self.assertNotIn("private error",m["content"])
    def test_legal_review_read_timeout_is_distinguished(self):
        calls=[]
        def handler(request):
            payload=json.loads(request.content);calls.append(payload)
            if payload["stream"]:
                return httpx.Response(200,text=sse(delta("Consult the source provision [S1]."),completed()))
            raise httpx.ReadTimeout("private vendor details")
        m=self.turn("Explain Article 21",handler)
        self.assertEqual(len(calls),2)
        self.assertEqual(m["review_status"],"withheld")
        self.assertEqual(m["review_reason"],"review_timeout")
        self.assertIn("connection timeout",m["content"])
        self.assertNotIn("Consult the source provision",m["content"])
    def test_fast_scope(self):
        for q in ["Explain Python and my landlord's rights","What are my consumer rights?","What is the latest law?"]:
            self.assertFalse(quick_general_eligible(q,"",{"provider":"gemini","generation_mode":"fast"},local_plan(q),[]))
        q="What is Python?"
        for options in [{"source_mode":"both"},{"generation_mode":"advanced"},{"workspace_mode":"research"},{"allow_general":False}]:
            self.assertFalse(quick_general_eligible(q,"",{"provider":"gemini","generation_mode":"fast",**options},local_plan(q),[]))
    def test_fast_deadline_prevents_another_provider_request(self):
        def handler(_):self.fail("Expired turn must not call provider")
        c=GeminiClient(KEY,fast_mode=True,transport=httpx.MockTransport(handler))
        c.deadline=time.monotonic()-1
        with self.assertRaises(httpx.ReadTimeout):
            c.create(model=DEFAULT_MODEL,messages=messages(),stream=True)
    def test_httpx_timeout_caps(self):
        def handler(request):
            self.assertLessEqual(request.extensions["timeout"]["connect"],8)
            self.assertEqual(request.extensions["timeout"]["read"],20)
            return httpx.Response(200,json=output('{"status":"pass","issues":[],"claims":[]}'))
        c=GeminiClient(KEY,fast_mode=True,transport=httpx.MockTransport(handler))
        c.create(model=DEFAULT_MODEL,messages=messages("Review the DRAFT against the evidence."))

if __name__=="__main__": unittest.main()
