"""Advanced workspace behavior; uses mock APIs and the bundled legal snapshot."""
import unittest
from unittest.mock import patch
from api_budget import BudgetClient, SessionGate, budget_for, RateLimited
from test_api_budget import Fake, Clock, Provider429
from test_workspace import MockGroq
import test_workspace
from workspace import Workspace
from rag_core import BM25Index, Passage
from turn_metrics import TurnMetrics

class AdvancedWorkspaceTests(unittest.TestCase):
    req = test_workspace.WorkspaceTests.req
    wait_done = test_workspace.WorkspaceTests.wait_done

    def test_metrics_clock(self):
        clock = Clock()
        m = TurnMetrics(clock=clock.clock)
        m.enter("retrieval"); clock.wait(.4)
        m.enter("generation"); m.request(); clock.wait(.6)
        data = m.snapshot(finished=True)
        self.assertEqual(data["elapsed_ms"], 1000)
        self.assertEqual(data["provider_requests"], 1)
        self.assertEqual([x["elapsed_ms"] for x in data["steps"]], [400,600])

    def test_opt_in_17_second_retry_and_disabled(self):
        clock = Clock()
        api = Fake([Provider429(17), "ok"])
        counts = []
        client = BudgetClient(api, SessionGate(clock.clock), "slot", budget_for(),
                              wait=clock.wait, max_retry_wait=30, on_request=lambda:counts.append(1))
        self.assertEqual(client.create(model="test"), "ok")
        self.assertEqual(len(counts),2)
        self.assertGreaterEqual(clock.now,17)
        clock = Clock()
        client = BudgetClient(Fake([Provider429(2),"ok"]), SessionGate(clock.clock), "slot",
                              budget_for(),wait=clock.wait,max_retry_wait=0)
        with self.assertRaises(RateLimited):client.create(model="test")
        self.assertEqual(clock.now,0)

    def test_pins_catalogue_and_isolation(self):
        w = Workspace()
        one = self.req(w,"/api/chats","POST")["body"]["id"]
        two = self.req(w,"/api/chats","POST")["body"]["id"]
        self.assertEqual(self.req(w,f"/api/chats/{one}","PATCH",{"pinned":True})["status"],200)
        rows = self.req(w,"/api/state")["body"]["chats"]
        self.assertEqual([r["id"] for r in rows],[one,two])
        self.assertTrue(rows[0]["pinned"])
        w.private = BM25Index([Passage("sensitive example string","session.pdf",1,"private-id",private=True)])
        w.private_count=1
        result = self.req(w,"/api/catalog")["body"]["documents"]
        self.assertTrue(any(r["id"]=="private-id" and r["private"] for r in result))
        self.assertNotIn("sensitive example string",str(result))
        self.assertFalse(any(r["id"]=="private-id" for r in self.req(Workspace(),"/api/catalog")["body"]["documents"]))

    def test_direct_source_metrics_without_api(self):
        w=Workspace()
        cid=self.req(w,"/api/chats","POST")["body"]["id"]
        with patch("workspace.Groq",side_effect=AssertionError("must not call provider")):
            response=self.req(w,f"/api/chats/{cid}/generate","POST",
                {"question":"What are fundamental rights?","model":"test","style":"Simple explanation"})
            m,_=self.wait_done(w,cid,response["body"]["id"])
        self.assertEqual(m["status"],"done")
        self.assertEqual(m["metrics"]["route"],"local source")
        self.assertEqual(m["metrics"]["provider_requests"],0)
        self.assertGreater(m["metrics"]["cited_passages"],0)
        self.assertIsNone(m["metrics"]["stage"])

    def test_reviewed_answer_metrics(self):
        w=Workspace()
        cid=self.req(w,"/api/chats","POST")["body"]["id"]
        with patch("workspace.Groq",MockGroq):
            response=self.req(w,f"/api/chats/{cid}/generate","POST",
               {"question":"What is BNS?","model":"test","style":"Detailed explanation"})
            m,preview=self.wait_done(w,cid,response["body"]["id"])
        self.assertFalse(preview)
        metrics=m["metrics"]
        self.assertEqual(metrics["review_status"],"passed")
        self.assertGreaterEqual(metrics["provider_requests"],2)
        self.assertGreater(metrics["retrieved_passages"],0)
        self.assertEqual(metrics["cited_passages"],len(m["sources"]))

if __name__=="__main__":unittest.main()
