"""Real-corpus local definitions and no-provider-call regression tests."""
import time
import unittest
import uuid
from pathlib import Path
from dataclasses import replace
from unittest.mock import patch
from rag_core import load_public
from source_definitions import definition_answer,eligible

ROOT=Path(__file__).resolve().parents[1]

class DefinitionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.passages=load_public(ROOT/"data"/"Vakeel_AI_Lightweight_RAG_Dataset.zip")
    def test_actual_bns_question(self):
        content,refs=definition_answer(self.passages,"What is BNS?","",{})
        self.assertIn("criminal offences",content)
        self.assertIn("[S1]",content)
        self.assertEqual(refs[0]["source_id"],"VKL-002")
        self.assertEqual(refs[0]["page"],1)
        self.assertTrue(refs[0]["url"].startswith("https://"))
        self.assertNotIn("discarded",content)
    def test_all_eight_definitions(self):
        for name,sid in [("BNSS","VKL-003"),("BSA","VKL-004"),("RTI","VKL-038"),
                         ("Consumer Protection Act","VKL-009"),("Code on Wages","VKL-030"),
                         ("Industrial Relations Code","VKL-031"),("Digital Personal Data Protection Act","VKL-013")]:
            answer,refs=definition_answer(self.passages,"What is "+name+"?","",{})
            self.assertEqual(refs[0]["source_id"],sid)
            self.assertIn("[S1]",answer)
    def test_multilingual(self):
        for q,lang,char in [("BNS అంటే ఏమిటి?","Telugu","నేర"),("BNS क्या है?","Hindi","अपराध"),("What is BNS?","English + Telugu","నేర")]:
            text,refs=definition_answer(self.passages,q,"",{"language":lang})
            self.assertIn(char,text)
            self.assertEqual(refs[0]["source_id"],"VKL-002")
    def test_private_wrong_identity_and_missing_evidence(self):
        p=next(p for p in self.passages if p.source_id=="VKL-002" and p.page==1 and "provisions relating to offences" in p.text)
        self.assertIsNone(definition_answer([replace(p,private=True)],"What is BNS?","",{}))
        self.assertIsNone(definition_answer([replace(p,source_id="wrong")],"What is BNS?","",{}))
        self.assertIsNone(definition_answer([replace(p,text="An Act to provide for the creation of fictional things.")],"What is BNS?","",{}))
        self.assertIsNone(definition_answer([],"What is BNS?","",{}))
    def test_scope_protects_complex_and_upload_questions(self):
        for q in ["What is BNS 1973?","What is BNS Section 318?","What is BNS if I was arrested?","What is BNS and how can I get bail?","What is Indian Contract Act?","What is Python?"]:
            self.assertFalse(eligible(q,"",{}))
        for s in [{"source_mode":"private"},{"source_mode":"both"},{"generation_mode":"advanced"},{"style":"Detailed explanation"}]:
            self.assertFalse(eligible("What is BNS?","",s))
        self.assertFalse(eligible("What is BNS?","prior question",{}))
    def test_zero_api_calls_even_without_key_or_during_cooldown(self):
        from workspace import Workspace
        from api_budget import key_fingerprint
        w=Workspace()
        w.rate_gate.block(key_fingerprint("test-key","openai/gpt-oss-120b"),60,True)
        def req(path,method="GET",body=None):
            return w.dispatch({"id":uuid.uuid4().hex,"path":path,"method":method,"body":body},server_key="")
        cid=req("/api/chats","POST")["body"]["id"]
        with patch("workspace.Groq",side_effect=AssertionError("No provider call allowed")) as groq:
            for credentials in ("","test-key"):
                res=req(f"/api/chats/{cid}/generate","POST",{"question":"What is BNS?","api_key":credentials})
                self.assertEqual(res["status"],200)
                mid=res["body"]["id"]
                for _ in range(500):
                    m=req(f"/api/chats/{cid}/progress/{mid}")["body"]
                    if m["status"]!="generating":break
                    time.sleep(.02)
                else:self.fail("timed out")
                self.assertEqual(m["status"],"done")
                self.assertEqual(m["review_status"],"source_definition")
                self.assertEqual(m["answer_mode"],"source_linked")
                self.assertIn("No Groq request",m["notice"])
                self.assertTrue(m["sources"])
                self.assertNotIn("discarded",m["content"])
            groq.assert_not_called()
            before=req(f"/api/chats/{cid}")["body"]["messages"]
            bad=req(f"/api/chats/{cid}/generate","POST",{"question":"What is BNS section 318?"})
            self.assertEqual(bad["status"],400)
            self.assertEqual(req(f"/api/chats/{cid}")["body"]["messages"],before)
if __name__=="__main__":unittest.main()
