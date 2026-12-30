"""Real corpus regression tests. No provider/API key required."""
import unittest
from pathlib import Path
from rag_core import Passage, BM25Index, load_public, make_messages
from question_router import local_plan, retrieve_planned
from reference_fallback import fallback_answer
from evidence_focus import consumer_rights_sources, consumer_rights_question, definition_priority
from api_budget import cap_passages,budget_for

ROOT=Path(__file__).resolve().parents[1]
Q="What are my consumer rights in India?"
class LiveRetrievalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ix=BM25Index(load_public(ROOT/"data"/"Vakeel_AI_Lightweight_RAG_Dataset.zip"))
    def test_reported_query_retrieves_both_pages(self):
        rows=retrieve_planned(self.ix,Q,"",local_plan(Q),k=3)
        self.assertEqual([(p.source_id,p.page) for p in rows[:2]],[("VKL-009",3),("VKL-009",4)])
        self.assertIn("right to be informed",rows[0].text)
        self.assertIn("right to consumer awareness",rows[1].text)
        evidence=cap_passages(rows,budget_for("fast"))
        self.assertEqual(evidence[:2],rows[:2])
        prompt=make_messages(Q,evidence,"English","Simple",compact=True)
        self.assertIn("List all directly supported items",prompt[0]["content"])
        self.assertIn("right to consumer awareness",prompt[1]["content"])
    def test_extract_exact_source_if_review_rejects(self):
        rows=retrieve_planned(self.ix,Q,"",local_plan(Q),k=3)
        text,refs=fallback_answer(Q,rows,"English","unsupported_claims")
        self.assertIn("original statutory reference",text)
        self.assertIn("right to be informed",text)
        self.assertIn("right to consumer awareness",text)
        self.assertIn("not a verified legal conclusion",text)
        self.assertEqual([r["page"] for r in refs[:2]],[3,4])
        self.assertEqual([r["id"] for r in refs[:2]],["R1","R2"])
    def test_no_false_claim_for_private_or_missing_pages(self):
        actual=consumer_rights_sources(self.ix.passages,Q)
        self.assertEqual(len(actual),2)
        self.assertEqual(consumer_rights_sources(actual[:1],Q),[])
        private=[Passage(p.text,p.title,p.page,p.source_id,url=p.url,private=True) for p in actual]
        self.assertEqual(consumer_rights_sources(private,Q),[])
        self.assertFalse(consumer_rights_question("What are my consumer rights if my order was damaged?"))
        self.assertFalse(consumer_rights_question("What are my consumer rights and how much can I claim?"))
    def test_generic_definition_quoted_phrase(self):
        relevant=Passage('“special term” means a test reference;',"Test snapshot",2,"VKL-test")
        irrelevant=Passage("special term special term","Other",1,"VKL-other")
        private=Passage('"special term" means private prose',"Private",1,"VKL-private",private=True)
        self.assertEqual(definition_priority([irrelevant,private,relevant],"What is special term?",3),[relevant])
        self.assertEqual(definition_priority([relevant],"How do I claim special term?",3),[])
        text,refs=fallback_answer("What is special term?",[relevant],"English","unsupported_claims")
        self.assertIn("means a test reference;",text)
        self.assertIn("not a verified legal conclusion",text)
    def test_other_topics_still_route(self):
        for q in ("What is BNS?","What is the RTI Act?","What is domestic violence?"):
            self.assertTrue(retrieve_planned(self.ix,q,"",local_plan(q),k=3))
        self.assertEqual(retrieve_planned(self.ix,"What is Python?","",local_plan("What is Python?"),k=3),[])

if __name__=="__main__":unittest.main()
