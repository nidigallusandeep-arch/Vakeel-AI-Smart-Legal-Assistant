"""Regression tests against the bundled reference corpus and fake API."""
import json
import threading
import time
import unittest
import uuid
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch

from api_budget import budget_for,cap_passages,is_error_echo
from constitution_outline import CATEGORY,focused_sources,groups_from_outline,render_overview,is_overview
from question_router import local_plan,retrieve_planned
from rag_core import load_public,BM25Index
from source_definitions import definition_answer
from workspace import Workspace

ROOT=Path(__file__).resolve().parents[1]
Q="what is fundamental rights"

class CorpusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index=BM25Index(load_public(ROOT/"data"/"Vakeel_AI_Lightweight_RAG_Dataset.zip"))
    def test_fundamental_rights_complete_from_actual_contents(self):
        rows=retrieve_planned(self.index,Q,"",local_plan(Q),k=3)
        self.assertEqual([p.page for p in rows],[5,6])
        self.assertTrue(all(p.category==CATEGORY for p in rows))
        self.assertEqual(cap_passages(rows,budget_for()),rows)
        groups=groups_from_outline(rows)
        self.assertEqual(len(groups),6)
        self.assertEqual([n for n,p in groups["Right to Freedom"]],["19","20","21","21A","22"])
        self.assertEqual([n for n,p in groups["Right to Constitutional Remedies"]],["32"])
        text,refs=definition_answer(self.index.passages,Q,"",{})
        for heading in groups:self.assertIn(heading,text)
        self.assertIn("conditions",text.lower())
        self.assertEqual([r["page"] for r in refs],[5,6])
    def test_multilingual_and_no_private_or_partial(self):
        p=self.index.passages
        for q,language,expected in [("ప్రాథమిక హక్కులు ఏమిటి?","Telugu","సమానత్వ"),
                                    ("मौलिक अधिकार क्या हैं?","Hindi","समानता")]:
            self.assertTrue(is_overview(q))
            answer,refs=definition_answer(p,q,"",{"language":language})
            self.assertIn(expected,answer)
            self.assertEqual(len(refs),2)
        rows=focused_sources(p,Q)
        self.assertIsNone(render_overview(rows[:1],Q))
        self.assertIsNone(render_overview([replace(x,private=True) for x in rows],Q))
        self.assertFalse(is_overview("What fundamental rights apply if I was arrested?"))
        self.assertFalse(is_overview("What are fundamental rights and how can I sue?"))
        self.assertIsNone(definition_answer(p,Q,"",{"source_mode":"private"}))
    def test_numbered_article_uses_operative_text(self):
        rows=retrieve_planned(self.index,"What is Article 21?","",local_plan("What is Article 21?"),k=3)
        self.assertEqual(rows[0].source_id,"VKL-001")
        self.assertGreater(rows[0].page,35)
        self.assertIn("Protection of life and personal liberty"," ".join(rows[0].text.split()))
        q="What is Article 21A?"
        rows=retrieve_planned(self.index,q,"",local_plan(q),k=3)
        self.assertEqual(rows[0].source_id,"VKL-001")
        self.assertIn("Right to education"," ".join(rows[0].text.split()))
    def test_domestic_protection_overview_evidence(self):
        from reference_fallback import fallback_answer
        q="What legal protections are available against domestic violence?"
        rows=retrieve_planned(self.index,q,"",local_plan(q),k=3)
        self.assertEqual([p.page for p in rows],[8,9,10])
        self.assertTrue(all(p.source_id=="VKL-020" for p in rows))
        self.assertEqual(cap_passages(rows,budget_for()),rows)
        text,refs=fallback_answer(q,rows,"English","unsupported_claims")
        self.assertIn("Protection orders",text)
        self.assertIn("Compensation orders",text)
        self.assertIn("headings only",text)
        self.assertEqual(len(refs),3)
    def test_broader_general_questions(self):
        for q in ("What is quantum computing?","What is the capital of Japan?"):
            self.assertEqual(local_plan(q).intent,"general")
            self.assertEqual(retrieve_planned(self.index,q,"",local_plan(q),k=3),[])
        self.assertEqual(local_plan("What are legal rights related to quantum computing?").intent,"legal")
    def test_provider_error_is_not_user_question(self):
        self.assertTrue(is_error_echo("Groq API rate limit reached (429). Provider retry time: about 22 seconds. If the quota is daily, wait for its reset."))
        self.assertFalse(is_error_echo("What is Groq's rate limit?"))

class RealtimeTests(unittest.TestCase):
    def req(self,w,path,method="GET",body=None,key="test-only"):
        return w.dispatch({"id":uuid.uuid4().hex,"path":path,"method":method,"body":body},server_key=key)
    def done(self,w,cid,mid):
        for _ in range(500):
            m=self.req(w,f"/api/chats/{cid}/progress/{mid}")["body"]
            if m["status"]!="generating":return m
            time.sleep(.01)
        self.fail("response did not complete")
    def test_offline_overview_even_with_rate_limit(self):
        from api_budget import key_fingerprint
        w=Workspace();cid=self.req(w,"/api/chats","POST")["body"]["id"]
        w.rate_gate.block(key_fingerprint("test-only","openai/gpt-oss-120b"),60,True)
        with patch("workspace.Groq",side_effect=AssertionError("Unexpected provider call")) as mock:
            for key in ("","test-only"):
                response=self.req(w,f"/api/chats/{cid}/generate","POST",{"question":Q},key=key)
                self.assertEqual(response["status"],200)
                m=self.done(w,cid,response["body"]["id"])
                self.assertEqual(m["status"],"done")
                self.assertIn("Right to Constitutional Remedies",m["content"])
                self.assertEqual(m["review_status"],"source_definition")
                self.assertEqual(len(m["sources"]),2)
            mock.assert_not_called()
    def test_local_consumer_rights_without_api_key(self):
        w=Workspace();cid=self.req(w,"/api/chats","POST")["body"]["id"]
        with patch("workspace.Groq",side_effect=AssertionError("Unexpected provider call")):
            result=self.req(w,f"/api/chats/{cid}/generate","POST",{"question":"What are my consumer rights in India?"},key="")
            self.assertEqual(result["status"],200)
            m=self.done(w,cid,result["body"]["id"])
            self.assertEqual(m["status"],"done")
            self.assertIn("right to consumer awareness",m["content"])
            self.assertEqual(len(m["sources"]),2)
    def test_general_preview_is_live_but_legal_draft_hidden(self):
        reached=threading.Event();release=threading.Event()
        class Provider:
            def __init__(self,**kw):self.chat=NS(completions=NS(create=self.create))
            def create(self,**kw):
                if kw["stream"]:
                    payload=json.loads(kw["messages"][-1]["content"])
                    text="Test-only answer"+(" [S1]" if payload["retrieved_excerpts"] else "")
                    return iter([NS(choices=[NS(delta=NS(content=text))])])
                reached.set()
                if not release.wait(5):raise RuntimeError("test synchronization timeout")
                payload=json.loads(kw["messages"][-1]["content"])
                claims=[{"claim":"Test-only answer","sources":["S1"],"verdict":"supported"}] if "[S1]" in payload["draft"] else []
                return NS(choices=[NS(message=NS(content=json.dumps({"status":"pass","issues":[],"claims":claims})))])
        w=Workspace();cid=self.req(w,"/api/chats","POST")["body"]["id"]
        with patch("workspace.Groq",Provider):
            for q,general in [("What is Python?",True),("What is BNS?",False)]:
                reached.clear();release.clear()
                result=self.req(w,f"/api/chats/{cid}/generate","POST",{"question":q,"style":"Detailed explanation"})
                self.assertEqual(result["status"],200)
                mid=result["body"]["id"]
                try:
                    self.assertTrue(reached.wait(5))
                    m=self.req(w,f"/api/chats/{cid}/progress/{mid}")["body"]
                    self.assertEqual(m["content"],"")
                    self.assertEqual(bool(m.get("preview")),general)
                finally:release.set()
                m=self.done(w,cid,mid)
                self.assertEqual(m["status"],"done")
                self.assertNotIn("preview",m)
                self.assertIn("Test-only answer",m["content"])
    def test_cooldown_timestamp_and_no_hidden_retry(self):
        class Limit(Exception):
            status_code=429
            response=NS(headers={"retry-after":"22"})
        class Provider:
            calls=0
            def __init__(self,**kw):self.chat=NS(completions=NS(create=self.create))
            def create(self,**kw):Provider.calls+=1;raise Limit()
        w=Workspace();cid=self.req(w,"/api/chats","POST")["body"]["id"]
        with patch("workspace.Groq",Provider):
            res=self.req(w,f"/api/chats/{cid}/generate","POST",{"question":"What is Python?"})
            self.assertEqual(res["status"],200)
            m=self.done(w,cid,res["body"]["id"])
            self.assertEqual(m["error_code"],"rate_limit")
            self.assertGreater(m["retry_at"],time.time()+18)
            self.assertEqual(m["content"],"")
            self.assertNotIn("preview",m)
            self.assertEqual(Provider.calls,1)
            q="What legal protections are available against domestic violence?"
            res=self.req(w,f"/api/chats/{cid}/generate","POST",{"question":q})
            m=self.done(w,cid,res["body"]["id"])
            self.assertEqual(m["error_code"],"rate_limit")
            self.assertEqual(m["answer_mode"],"reference_only")
            self.assertIn("Protection orders",m["content"])
            self.assertTrue(all(s["id"].startswith("R") for s in m["sources"]))
            self.assertEqual(Provider.calls,1) # cooldown did not call provider

if __name__=="__main__":unittest.main()
