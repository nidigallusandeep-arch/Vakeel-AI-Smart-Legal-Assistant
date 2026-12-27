"""Real-corpus routing and bounded graph tests; provider output is simulated."""
import json
from pathlib import Path
from types import SimpleNamespace as NS
import unittest
from rag_core import BM25Index, Passage, load_public, topic_context
from question_router import plan_question, retrieve_planned, QuestionPlan
from answer_review import review_answer, rule_issues

ROOT=Path(__file__).resolve().parents[1]

class FakeClient:
    def __init__(self,*replies):
        self.replies=list(replies);self.calls=[]
        self.chat=NS(completions=NS(create=self.create))
    def create(self,**kwargs):
        self.calls.append(kwargs)
        if not self.replies:raise AssertionError("Unexpected provider call")
        value=self.replies.pop(0)
        if isinstance(value,Exception):raise value
        return NS(choices=[NS(message=NS(content=value if isinstance(value,str) else json.dumps(value)))])

PASS={"status":"pass","issues":[],"claims":[]}

class AdvancedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ix=BM25Index(load_public(ROOT/"data"/"Vakeel_AI_Lightweight_RAG_Dataset.zip"))
    def plan(self,q,*queries,intent="legal",prior=""):
        return plan_question(FakeClient({"intent":intent,"queries":list(queries)}),"test",q,prior)
    def test_numbered_statutes_not_incidental_mentions(self):
        for q,needle,title in [
          ("What is Section 318 of BNS?","318. (1)","Bharatiya Nyaya Sanhita"),
          ("What is Article 21 of the Constitution?","life and personal liberty","Constitution of India"),
          ("What is Section 482 of BNSS?","482. (1)","Bharatiya Nagarik Suraksha Sanhita"),
        ]:
            with self.subTest(q=q):
                rows=retrieve_planned(self.ix,q,"",self.plan(q,q))
                self.assertIn(title,rows[0].title)
                self.assertIn(needle,rows[0].text)
    def test_legal_topics_coverage(self):
        pairs=[
         ("My cheque bounced","Negotiable Instruments Act cheque dishonour","Negotiable Instruments Act"),
         ("What can I do about domestic violence?","Protection of Women from Domestic Violence","Protection of Women from Domestic Violence"),
         ("I bought a defective product","Consumer Protection Act defective goods","Consumer Protection Act"),
         ("How can I get free legal aid?","Legal Services Authorities Act legal aid","Legal Services Authorities Act"),
         ("What is RERA?","Real Estate Regulation and Development Act","Real Estate"),
         ("Explain RTI","Right to Information Act","Right to Information Act"),
         ("What is a transfer of property?","Transfer of Property Act","Transfer of Property Act"),
         ("What are my digital privacy rights?","Digital Personal Data Protection Act","Digital Personal Data Protection Act"),
        ]
        for q,rewrite,title in pairs:
            with self.subTest(q=q):
                rows=retrieve_planned(self.ix,q,"",self.plan(q,rewrite),k=6)
                self.assertTrue(any(title in r.title for r in rows))
    def test_multilingual_query_plan(self):
        q="నా చెక్కు బౌన్స్ అయింది"
        p=self.plan(q,"Negotiable Instruments Act cheque dishonour")
        rows=retrieve_planned(self.ix,q,"",p)
        self.assertTrue(any("Negotiable Instruments Act" in r.title for r in rows))
    def test_multi_part_coverage(self):
        q="Compare BNS and BNSS"
        plan=self.plan(q,"Bharatiya Nyaya Sanhita","Bharatiya Nagarik Suraksha Sanhita")
        rows=retrieve_planned(self.ix,q,"",plan,k=6)
        self.assertTrue(any("Bharatiya Nyaya Sanhita" in r.title for r in rows))
        self.assertTrue(any("Bharatiya Nagarik Suraksha" in r.title for r in rows))
    def test_planner_no_document_or_old_answer(self):
        c=FakeClient({"intent":"legal","queries":["consumer protection complaint"]})
        plan=plan_question(c,"test","Where can I file a complaint?","Defective product")
        payload=json.loads(c.calls[0]["messages"][1]["content"])
        self.assertEqual(set(payload),{"current_question","follow_up_topic"})
        self.assertEqual(payload["follow_up_topic"],"Defective product")
        self.assertTrue(plan.planned)
    def test_gibberish_planner_fallback(self):
        q="What are the protections against domestic violence?"
        for reply in ("not json",RuntimeError("secret"),{"intent":"legal","queries":["x"*800]}):
            p=plan_question(FakeClient(reply),"test",q)
            self.assertFalse(p.planned)
            self.assertEqual(p.intent,"legal")
            self.assertTrue(retrieve_planned(self.ix,q,"",p))
    def test_general_skips_public_corpus(self):
        q="Explain a Python list"
        p=self.plan(q,intent="general")
        self.assertEqual(p.queries,())
        self.assertEqual(retrieve_planned(self.ix,q,"",p),[])
    def test_legal_hint_not_bypassed_by_general_plan(self):
        q="What is anticipatory bail?"
        p=self.plan(q,intent="general")
        self.assertEqual(p.intent,"legal")
        self.assertTrue(retrieve_planned(self.ix,q,"",p))
    def test_document_overview_multiple_uploads(self):
        rows=[Passage(f"Private excerpt {i}","contract.pdf",i,"privA",private=True) for i in range(1,9)]
        rows += [Passage(f"Other excerpt {i}","lease.pdf",i,"privB",private=True) for i in range(1,9)]
        q="Summarize my uploaded PDF"
        p=self.plan(q,intent="general")
        got=retrieve_planned(BM25Index(rows),q,"",p,k=6)
        self.assertEqual(len(got),6)
        self.assertEqual({r.source_id for r in got},{"privA","privB"})
        self.assertTrue(all(r.private for r in got))
    def test_followup_does_not_repeat_previous_question(self):
        h=[{"role":"user","content":"What is RERA?"},{"role":"assistant","content":"Earlier answer"}]
        self.assertEqual(topic_context(h,"What is the deadline?"),"What is RERA?")
        self.assertEqual(topic_context(h,"Explain Python lists"),"")
    def test_general_review_without_citations(self):
        draft="A Python list is an ordered collection of items."
        result=review_answer(FakeClient(PASS),"test","Explain a Python list",[],"English","Simple","",draft,plan_intent="general")
        self.assertEqual((result.status,result.text),("passed",draft))
    def test_legal_missing_sources_cautious_review(self):
        draft="The selected references do not confirm the applicable law. Please share the state and relevant dates."
        result=review_answer(FakeClient(PASS),"test","My landlord kept my deposit",[],"English","Simple","",draft)
        self.assertEqual(result.status,"passed")
        self.assertEqual(result.text,draft)
    def test_unverified_statute_requires_revision(self):
        draft="Section 999 of the Act guarantees your claim."
        fixed="The available references do not confirm the law that applies. Please share the relevant document and state."
        client=FakeClient(fixed,PASS)
        out=review_answer(client,"test","Can I claim compensation?",[],"English","Simple","",draft)
        self.assertEqual(out.status,"revised")
        self.assertNotIn("999",out.text)
        self.assertEqual(len(client.calls),2)
    def test_banking_and_labour_checks_scoped(self):
        p=Passage("Interest mentioned in a banking excerpt","test",1,"test")
        self.assertFalse(rule_issues("The document discusses interest [S1].","Explain banking interest","",[p],"English"))
    def test_malformed_reviewer_no_publish(self):
        draft="A draft that should not be published"
        out=review_answer(FakeClient("invalid JSON"),"test","Explain Python",[],"English","Simple","",draft,plan_intent="general")
        self.assertEqual(out.status,"withheld")
        self.assertNotIn(draft,out.text)
    def test_strict_mode_never_uncited(self):
        out=review_answer(FakeClient(),"test","Explain unknown law",[],"English","Simple","","Draft",allow_general=False)
        self.assertEqual(out.status,"withheld")

if __name__=="__main__":unittest.main()
