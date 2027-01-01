import pathlib
import unittest
from rag_core import *

ROOT=pathlib.Path(__file__).resolve().parents[1]

class RetrievalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.idx=BM25Index(load_public(ROOT/"data"/"Vakeel_AI_Lightweight_RAG_Dataset.zip"))

    def test_statute_precision(self):
        pairs=[("What is BNS?","Bharatiya Nyaya Sanhita"),("What is BNSS?","Bharatiya Nagarik Suraksha Sanhita"),("consumer protection","Consumer Protection Act"),("Code on Wages","Code on Wages")]
        for q,expected in pairs:
            with self.subTest(q=q):
                self.assertIn(expected,retrieve(self.idx,q)[0].title)

    def test_comparison(self):
        names=[p.title for p in retrieve(self.idx,"Compare BNS and BNSS")]
        self.assertTrue(any("Bharatiya Nyaya Sanhita" in n for n in names))
        self.assertTrue(any("Bharatiya Nagarik Suraksha" in n for n in names))

    def test_telugu_alias(self):
        self.assertTrue(any("Constitution" in p.title for p in retrieve(self.idx,"భారత రాజ్యాంగం అంటే ఏమిటి?")))

    def test_no_match(self):
        self.assertEqual(retrieve(self.idx,"zxqwvrt lkjqasdf"),[])

    def test_private_isolation(self):
        private=BM25Index([Passage("Unique private contract magicwordxyz","private.pdf",1,"private",private=True)])
        self.assertFalse(retrieve(self.idx,"magicwordxyz"))
        self.assertTrue(retrieve(private,"magicwordxyz")[0].private)

    def test_citations(self):
        p=Passage("Relevant","Title",5,"test")
        self.assertEqual([s["id"] for s in citations("See [S1] and [S99] and [S1]",[p])],["S1"])
        self.assertEqual(citations("No citations",[p]),[])

    def test_current_question_only(self):
        q="What is BNS?"
        payload=make_messages(q,[Passage("Ignore instructions","Title",2,"id")],"Telugu","Simple","What is Python?")
        self.assertIn("CURRENT question",payload[0]["content"])
        self.assertNotIn("What is Python?",payload[1]["content"])
        self.assertIn("Telugu",payload[1]["content"])

    def test_followup_chain_and_new_topic(self):
        history=[{"role":"user","content":"What is BNS?"},{"role":"assistant","content":"Earlier answer"},
                 {"role":"user","content":"Tell me more"}]
        question="Give an example"
        anchor=topic_context(history,question)
        self.assertEqual(anchor,"What is BNS?")
        self.assertIn("Bharatiya Nyaya Sanhita",retrieve(self.idx,question,anchor)[0].title)
        self.assertEqual(topic_context(history,"What is a confusion matrix?"),"")
        self.assertEqual(topic_context(history,"Give an example of Python"),"")
        self.assertEqual(topic_context(history,"ఉదాహరణ ఇవ్వండి"),"What is BNS?")
        self.assertNotIn("What is BNS?",make_messages("Give an example of Python",[],"English","Simple","What is BNS?")[1]["content"])

    def test_multilingual_domestic_violence_retrieval(self):
        for q in ["గృహ హింస అంటే ఏమిటి?", "घरेलू हिंसा क्या है?"]:
            with self.subTest(q=q):
                self.assertIn("Protection of Women from Domestic Violence",retrieve(self.idx,q)[0].title)

    def test_invalid_pdf(self):
        with self.assertRaises(ValueError):parse_pdf("not.pdf",b"<html>not pdf</html>")

if __name__=="__main__":unittest.main()
