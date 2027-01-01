"""Actual-corpus regression for the reported long Telangana deposit question."""
import json
import unittest
import time
import uuid
from unittest.mock import patch
from types import SimpleNamespace as NS
from workspace import Workspace
from pathlib import Path

from api_budget import budget_for,cap_passages
from question_router import local_plan,retrieve_planned,QuestionPlan
from rag_core import BM25Index,Passage,load_public,make_messages
from reference_fallback import fallback_answer
from tenancy_updates import TS_RENT_ID,CONTRACT_ID,TS_AID_ID,AP_ID

ROOT=Path(__file__).resolve().parents[1]
QUESTION=("My landlord is refusing to return my ₹50,000 security deposit even though I have "
          "vacated the house and paid all pending rent. What are my legal rights, what documents "
          "should I collect, and what legal remedies may be available in Telangana?")
class TenancyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index=BM25Index(load_public(ROOT/"data"/"Vakeel_AI_Lightweight_RAG_Dataset.zip"))
    def retrieve(self,q,prior="",plan=None,k=3,index=None):
        return retrieve_planned(index or self.index,q,prior,plan or local_plan(q,prior),k=k)
    def test_long_exact_question_fits_fast_budget(self):
        plan=local_plan(QUESTION)
        self.assertEqual(plan.intent,"legal")
        self.assertTrue(any(len(q)<100 for q in plan.queries[1:]))
        rows=cap_passages(self.retrieve(QUESTION),budget_for("fast"))
        self.assertEqual([p.source_id for p in rows],[TS_RENT_ID,CONTRACT_ID,TS_AID_ID])
        self.assertTrue(all(p.url.startswith("https://") for p in rows))
    def test_telugu_hindi(self):
        for q in ["హైదరాబాద్‌లో అద్దె డిపాజిట్ తిరిగి ఇవ్వడం లేదు",
                  "हैदराबाद में मकान मालिक जमा वापस नहीं कर रहा"]:
            self.assertEqual(self.retrieve(q)[0].source_id,TS_RENT_ID)
    def test_wrong_state_model_rewrite(self):
        plan=QuestionPlan("legal",("Andhra Pradesh Residential and Non-Residential Premises Tenancy Act security deposit",),True)
        ids=[p.source_id for p in self.retrieve(QUESTION,plan=plan,k=10)]
        self.assertNotIn(AP_ID,ids)
        self.assertIn(TS_RENT_ID,ids)
    def test_state_unknown(self):
        ids=[p.source_id for p in self.retrieve("My landlord will not return the deposit",k=10)]
        self.assertEqual(ids,[CONTRACT_ID])
    def test_andhra_keeps_andhra_sources(self):
        ids=[p.source_id for p in self.retrieve("My landlord kept my deposit in Andhra Pradesh",k=6)]
        self.assertIn(AP_ID,ids)
        self.assertIn(CONTRACT_ID,ids)
        self.assertNotIn(TS_RENT_ID,ids)
        self.assertNotIn(TS_AID_ID,ids)
    def test_two_states(self):
        ids=[p.source_id for p in self.retrieve("Compare rental deposit rules in Telangana and Andhra Pradesh",k=3)]
        self.assertIn(TS_RENT_ID,ids)
        self.assertIn(AP_ID,ids)
        self.assertIn(CONTRACT_ID,ids)
    def test_private_index_isolation(self):
        private=BM25Index([Passage("The landlord shall refund the rental security deposit","lease.pdf",1,"UPLOAD-x",private=True)])
        rows=self.retrieve(QUESTION,index=private,k=8)
        self.assertTrue(rows)
        self.assertTrue(all(p.private for p in rows))
    def test_answer_prompt_conditions(self):
        msg=make_messages(QUESTION,self.retrieve(QUESTION),"English","Detailed")
        self.assertIn("Never treat an Andhra Pradesh statute as proof of Telangana law",msg[0]["content"])
        self.assertIn("rental_deposit",json.loads(msg[1]["content"])["topic_route"])
    def test_source_only_fallback(self):
        rows=self.retrieve(QUESTION)
        body,refs=fallback_answer(QUESTION,rows,"English","unsupported_claims")
        self.assertIn("not a verified legal conclusion",body)
        self.assertIn("section 7 applies",body)
        self.assertIn("itemised reason",body)
        self.assertEqual([r["source_id"] for r in refs],[TS_RENT_ID,CONTRACT_ID,TS_AID_ID])
        self.assertTrue(all(r["id"].startswith("R") for r in refs))
    def test_workspace_repeated_reviewer_rejection_displays_only_source_notes(self):
        unsafe="Your full deposit must be returned within 24 hours [S1]."
        class Provider:
            def __init__(self,**kw):self.chat=NS(completions=NS(create=self.create))
            def create(self,**kw):
                if kw["stream"]:
                    return iter([NS(choices=[NS(delta=NS(content=unsafe))])])
                if "Return JSON only" in kw["messages"][0]["content"]:
                    raw=json.dumps({"status":"revise","issues":["Unsupported deadline"],"claims":[
                        {"claim":"24 hour deadline","sources":["S1"],"verdict":"unsupported"}]})
                else:raw=unsafe
                return NS(choices=[NS(message=NS(content=raw))])
        w=Workspace()
        def req(path,method="GET",body=None):
            return w.dispatch({"id":uuid.uuid4().hex,"path":path,"method":method,"body":body},server_key="test")
        cid=req("/api/chats","POST")["body"]["id"]
        with patch("workspace.Groq",Provider):
            r=req(f"/api/chats/{cid}/generate","POST",{"question":QUESTION,"model":"test"})
            mid=r["body"]["id"]
            for _ in range(500):
                m=req(f"/api/chats/{cid}/progress/{mid}")["body"]
                if m["status"]!="generating":break
                time.sleep(.02)
            else:self.fail("Timed out")
        self.assertEqual(m["answer_mode"],"reference_only")
        self.assertEqual(m["review_reason"],"unsupported_claims")
        self.assertNotIn("24 hours",m["content"])
        self.assertIn("itemised reason",m["content"])
        self.assertEqual(len(m["sources"]),3)
        self.assertTrue(all(x["id"].startswith("R") for x in m["sources"]))
    def test_unrelated_queries_unchanged(self):
        self.assertEqual(self.retrieve("Explain Python"),[])
        self.assertEqual(self.retrieve("zxqwvrt lkjqasdf"),[])
        self.assertFalse(any(p.source_id.startswith("UPDATE-TENANCY-") for p in self.retrieve("What is BNS?")))
    def test_multi_domain(self):
        rows=self.retrieve("My employer has not paid my salary and my landlord kept my deposit in Telangana")
        self.assertTrue(any(p.source_id.startswith("UPDATE-LABOUR-") for p in rows))
        self.assertTrue(any(p.source_id.startswith("UPDATE-TENANCY-") for p in rows))
    def test_followup(self):
        rows=self.retrieve("What documents do I need?",QUESTION)
        self.assertIn(CONTRACT_ID,[p.source_id for p in rows])
if __name__=="__main__":unittest.main()
