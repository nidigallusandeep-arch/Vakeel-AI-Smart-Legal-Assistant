"""Actual corpus retrieval, route isolation and deterministic guard regression."""
from pathlib import Path
import json
import unittest
from datetime import date
from rag_core import (BM25Index, Passage, load_public, retrieve, make_messages,
                      topic_context, normalize_citations, citations, final_answer_guard)
from legal_updates import date_metadata

ROOT=Path(__file__).resolve().parents[1]
QUESTION=("My employer has not paid my salary for the last three months and terminated me without notice. "
          "What are my legal rights under Indian labour laws, where can I file a complaint, "
          "and what documents are required to claim my unpaid salary?")
BANK="My bank account was hacked after an OTP scam. What should I do?"

class LabourAccuracyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index=BM25Index(load_public(ROOT/"data"/"Vakeel_AI_Lightweight_RAG_Dataset.zip"))
    def test_exact_reported_question(self):
        rows=retrieve(self.index,QUESTION,k=6)
        ids=[r.source_id for r in rows]
        self.assertTrue(all(x.startswith("UPDATE-LABOUR-") for x in ids))
        self.assertIn("UPDATE-LABOUR-WAGES-17",ids)
        self.assertIn("UPDATE-LABOUR-CLAIMS-45",ids)
        self.assertIn("UPDATE-LABOUR-IR-70",ids)
        self.assertIn("UPDATE-LABOUR-COMPLAINT",ids)
        self.assertEqual(len(ids),len(set(ids)))
        messages=make_messages(QUESTION,rows,"English","Detailed",BANK)
        self.assertIn("EMPLOYMENT QUESTIONS ONLY",messages[0]["content"])
        self.assertNotIn("BANKING / FINANCIAL",messages[0]["content"])
        self.assertNotIn("OTP",messages[0]["content"])
        self.assertNotIn("OTP",messages[1]["content"])
        self.assertTrue(all(x["pdf_page"] is None and x["source_url"].startswith("https://")
                            for x in json.loads(messages[1]["content"])["retrieved_excerpts"]))
    def test_hybrid_unrelated_ranks_filtered(self):
        bad=next(i for i,p in enumerate(self.index.passages) if p.source_id=="UPDATE-CYBER")
        bad2=next(i for i,p in enumerate(self.index.passages) if p.source_id=="VKL-032")
        class WrongSemantic:
            def ranks(self, query,k=24):return [(bad,.99),(bad2,.95)]
        rows=retrieve(self.index,QUESTION,semantic=WrongSemantic())
        self.assertTrue(rows)
        self.assertNotIn("UPDATE-CYBER",[r.source_id for r in rows])
        self.assertNotIn("VKL-032",[r.source_id for r in rows])
    def test_banking_preserved(self):
        rows=retrieve(self.index,BANK)
        self.assertIn("UPDATE-CYBER",[r.source_id for r in rows])
        self.assertTrue(any(r.source_id.startswith("UPDATE-RBI") for r in rows))
        prompt=make_messages(BANK,rows,"English","Detailed",QUESTION)[0]["content"]
        self.assertIn("BANKING / FINANCIAL",prompt)
        self.assertNotIn("EMPLOYMENT QUESTIONS ONLY",prompt)
    def test_no_unrelated_special_instructions(self):
        q="What is a confusion matrix?"
        prompt=make_messages(q,[],"English","Simple",QUESTION)[0]["content"]
        self.assertNotIn("OTP",prompt)
        self.assertNotIn("EMPLOYMENT QUESTIONS ONLY",prompt)
    def test_followup_and_new_topic(self):
        h=[{"role":"user","content":BANK},{"role":"assistant","content":"old answer"},
           {"role":"user","content":QUESTION}]
        follow="Where can I file a complaint?"
        prior=topic_context(h,follow)
        self.assertEqual(prior,QUESTION)
        self.assertTrue(any(p.source_id=="UPDATE-LABOUR-COMPLAINT" for p in retrieve(self.index,follow,prior)))
        self.assertEqual(topic_context(h,"What is BNS?"),"")
        self.assertEqual(topic_context(h,"What are consumer rights?"),"")
    def test_multilingual_wage_questions(self):
        for q in ["నా యజమాని నాకు జీతం చెల్లించలేదు. ఫిర్యాదు ఎలా చేయాలి?",
                  "मेरे नियोक्ता ने वेतन नहीं दिया। शिकायत कहाँ करूँ?"]:
            rows=retrieve(self.index,q)
            self.assertTrue(any(p.source_id=="UPDATE-LABOUR-WAGES-17" for p in rows))
    def test_minimum_wages(self):
        rows=retrieve(self.index,"What is the minimum wage in Telangana?")
        self.assertEqual(rows[0].source_id,"UPDATE-LABOUR-MINIMUM-WAGE")
        self.assertIn("notification",rows[0].text)
    def test_date_boundary(self):
        key="UPDATE-LABOUR-WAGES-17"
        self.assertIn("not yet",date_metadata(key,date(2025,11,20))["calendar_status"])
        self.assertIn("within",date_metadata(key,date(2025,11,21))["calendar_status"])
        rows=retrieve(self.index,QUESTION+" It happened 2024-07-20.")
        payload=json.loads(make_messages(QUESTION+" It happened 2024-07-20.",rows,"English","Simple")[1]["content"])
        self.assertEqual(payload["mentioned_dates_not_assigned_to_events"],["2024-07-20"])
        self.assertTrue(any("not yet" in c.get("calendar_status","")
                            for r in payload["retrieved_excerpts"] for c in r.get("calendar_checks_for_mentioned_dates",[])))
    def test_citation_normalization(self):
        p=Passage("Relevant","Title",1,"source")
        normalized=normalize_citations("See 【S1】 and [[S1]] or [S900].",[p])
        self.assertIn("[S1]",normalized)
        self.assertNotIn("[S900]",normalized)
        self.assertEqual([x["id"] for x in citations("See 【S1】 and [S900].",[p])],["S1"])
    def test_guard_rejects_only_reported_leakage(self):
        answer="Salary is due. An OTP does not guarantee a refund."
        self.assertTrue(final_answer_guard(answer,QUESTION,"","English")[1])
        self.assertFalse(final_answer_guard("Preserve bank statements.",QUESTION,"","English")[1])
        self.assertFalse(final_answer_guard(answer,BANK,"","English")[1])
        self.assertFalse(final_answer_guard(answer,QUESTION+" My employer requested an OTP.","","English")[1])
    def test_private_only(self):
        p=Passage("The employer shall pay unpaid wages before a final settlement.","private.pdf",1,"UPLOAD-private",private=True)
        rows=retrieve(BM25Index([p]),"My employer has delayed wages and unpaid salary.")
        self.assertTrue(rows)
        self.assertTrue(all(p.private for p in rows))
    def test_general_questions_no_labour_injection(self):
        for q in ["What is BNS?","What is a confusion matrix?","What is salary prediction using ML?"]:
            self.assertFalse(any(r.source_id.startswith("UPDATE-LABOUR-") for r in retrieve(self.index,q)))

if __name__=="__main__":unittest.main()
