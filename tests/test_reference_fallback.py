"""Actual-corpus and simulated-provider regression for safer fallback."""
import json
import time
import unittest
import uuid
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace as NS
from rag_core import BM25Index, load_public, Passage
from question_router import local_plan,retrieve_planned
from answer_review import review_answer
from reference_fallback import fallback_answer,statute_title,opening_reference
from workspace import Workspace

ROOT=Path(__file__).resolve().parents[1]
DRAFT="Unsupported model draft that must remain hidden [S1]."

class Completion:
    def __init__(self,answer,finish_reason=None):
        self.chat=NS(completions=NS(create=lambda **kw:NS(choices=[NS(message=NS(content=answer),finish_reason=finish_reason)])))

class FallbackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ix=BM25Index(load_public(ROOT/"data"/"Vakeel_AI_Lightweight_RAG_Dataset.zip"))
    def rows(self,q):
        return retrieve_planned(self.ix,q,"",local_plan(q),k=3)
    def test_named_statute_opening_from_actual_corpus(self):
        for q,title in [("What is BNS?","Bharatiya Nyaya Sanhita, 2023"),
                        ("What is BNSS?","Bharatiya Nagarik Suraksha Sanhita, 2023"),
                        ("What is the Consumer Protection Act?","Consumer Protection Act, 2019"),
                        ("BNS అంటే ఏమిటి?","Bharatiya Nyaya Sanhita, 2023")]:
            with self.subTest(q=q):
                matched=opening_reference(self.rows(q),q)
                self.assertIsNotNone(matched)
                p,quote=matched
                self.assertEqual(p.title,title)
                self.assertIn(quote," ".join(p.text.split()))
    def test_no_wrong_date_or_personal_query(self):
        for q in ["What is BNS 1973?","What is BNS if I was arrested last night?","How do I apply for bail?"]:
            self.assertIsNone(statute_title(q))
        self.assertEqual(statute_title("What is BNS 2023?"),"Bharatiya Nyaya Sanhita, 2023")
    def test_public_reference_not_model_claim(self):
        q="What is BNS?"
        text,refs=fallback_answer(q,self.rows(q),"English","review_invalid")
        self.assertNotIn(DRAFT,text)
        self.assertIn("not a verified legal conclusion",text)
        self.assertIn("usable structured result",text)
        self.assertIn("An Act to consolidate",text)
        self.assertEqual(refs[0]["id"],"R1")
        self.assertTrue(all(r["id"].startswith("R") for r in refs))
        self.assertEqual(refs[0]["page"],1)
    def test_private_document_not_public_statute_opening(self):
        p=Passage("An Act to establish arbitrary rules.","Bharatiya Nyaya Sanhita, 2023",1,"UPLOAD-x",private=True)
        self.assertIsNone(opening_reference([p],"What is BNS?"))
        text,refs=fallback_answer("What is BNS?",[p],"English","review_unavailable")
        self.assertNotIn("establish arbitrary rules",text)
        self.assertTrue(refs[0]["private"])
    def test_no_evidence_does_not_invent_sources(self):
        text,refs=fallback_answer("Unknown detail",[],"English","review_unavailable")
        self.assertFalse(refs)
        self.assertIn("review could not be completed",text)
    def test_review_budget_reason(self):
        q="What is BNS?"
        out=review_answer(Completion("",finish_reason="length"),"test",q,self.rows(q),"English","Simple","",DRAFT)
        self.assertEqual(out.status,"withheld")
        self.assertEqual(out.reason,"review_budget")
        self.assertNotIn(DRAFT,out.text)
    def test_review_invalid_reason(self):
        q="What is BNS?"
        out=review_answer(Completion("This is not JSON"),"test",q,self.rows(q),"English","Simple","",DRAFT)
        self.assertEqual(out.status,"withheld")
        self.assertEqual(out.reason,"review_invalid")
    def test_workspace_uses_fallback_not_unreviewed_draft(self):
        class MockProvider:
            calls=0
            def __init__(self,**kw):self.chat=NS(completions=NS(create=self.create))
            def create(self,**kw):
                MockProvider.calls+=1
                if kw["stream"]:
                    return iter([NS(choices=[NS(delta=NS(content=DRAFT))])])
                return NS(choices=[NS(message=NS(content="invalid structured result"))])
        w=Workspace()
        def req(path,method="GET",body=None):return w.dispatch({"id":uuid.uuid4().hex,"path":path,"method":method,"body":body},server_key="test")
        cid=req("/api/chats","POST")["body"]["id"]
        with patch("workspace.Groq",MockProvider):
            r=req(f"/api/chats/{cid}/generate","POST",{"question":"What is BNS?","model":"test","style":"Detailed explanation"})
            mid=r["body"]["id"]
            for _ in range(500):
                m=req(f"/api/chats/{cid}/progress/{mid}")["body"]
                if m["status"]!="generating":break
                time.sleep(.02)
            else:self.fail("Timed out")
        self.assertEqual(m["status"],"done")
        self.assertEqual(m["answer_mode"],"reference_only")
        self.assertEqual(m["review_status"],"withheld")
        self.assertEqual(m["review_reason"],"review_invalid")
        self.assertNotIn(DRAFT,m["content"])
        self.assertTrue(m["sources"])
        self.assertTrue(all(s["id"].startswith("R") for s in m["sources"]))
        self.assertEqual(MockProvider.calls,2)
        self.assertEqual(len(w.answer_cache.data),0)

if __name__=="__main__":unittest.main()
