"""Regression tests for natural-language consumer queries (no hosted API)."""
import unittest
from dataclasses import replace
from pathlib import Path
from rag_core import BM25Index, load_public, make_messages
from question_router import local_plan, retrieve_planned
from evidence_focus import consumer_purchase_dispute, consumer_purchase_sources
from api_budget import budget_for, cap_passages
from reference_fallback import fallback_answer

Q = "What are my rights if an online seller refuses to refund a damaged product?"
ROOT = Path(__file__).resolve().parents[1]

class ConsumerPurchaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ix = BM25Index(load_public(ROOT/"data"/"Vakeel_AI_Lightweight_RAG_Dataset.zip"))

    def rows(self, question=Q):
        return cap_passages(retrieve_planned(self.ix, question, "", local_plan(question), k=3),
                            budget_for("fast"))

    def test_actual_question_returns_complete_evidence(self):
        rows = self.rows()
        self.assertEqual([(p.source_id,p.page) for p in rows],
                         [("VKL-009",21),("VKL-009",10),("VKL-009",3)])
        self.assertIn("Where the District Commission is satisfied",rows[0].text)
        self.assertIn("(b) to replace", rows[0].text)
        self.assertIn("(c) to return", rows[0].text)
        self.assertIn("period stipulated", rows[1].text)
        self.assertIn("offline or online transactions",rows[2].text)
        self.assertIn("commercial purpose",rows[2].text)
        prompt = make_messages(Q,rows,"English","Simple explanation",compact=True)
        self.assertIn("conditional order",prompt[0]["content"])
        self.assertIn("Where the District Commission",prompt[1]["content"])

    def test_natural_variants(self):
        for q in ("Can I get a refund for a defective phone?",
                  "The shop sold a faulty item and refuses a replacement.",
                  "What are my rights for a broken product?"):
            with self.subTest(q=q):
                self.assertEqual(local_plan(q).intent,"legal")
                self.assertEqual(self.rows(q)[0].page,21)

    def test_not_unrelated_domains(self):
        for q in ("How do I refund a personal loan?", "What are consumer rights?",
                  "What is Python?", "How do I repair a broken phone?"):
            self.assertFalse(consumer_purchase_dispute(q))

    def test_no_private_or_incomplete_source_reconstruction(self):
        candidates=[p for p in self.ix.passages if p.source_id=="VKL-009"]
        private=[replace(p,private=True) for p in candidates]
        self.assertEqual(consumer_purchase_sources(private,Q),[])
        only_one=[p for p in candidates if p.page==21][:1]
        self.assertEqual(consumer_purchase_sources(only_one,Q),[])

    def test_fallback_quotes_sources_not_draft(self):
        rows=self.rows()
        text, refs=fallback_answer(Q,rows,"English","unsupported_claims")
        self.assertIn(rows[0].text,text)
        self.assertIn(rows[1].text,text)
        self.assertIn("not a verified legal conclusion",text)
        self.assertIn("unreviewed draft was discarded",text)
        self.assertEqual([r["page"] for r in refs],[21,10,3])

if __name__=="__main__":
    unittest.main()
