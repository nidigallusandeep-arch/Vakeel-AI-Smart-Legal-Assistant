"""Simulated quota/caching tests. No provider credentials or waiting required."""
import json
import time
import uuid
import unittest
from types import SimpleNamespace as NS
from unittest.mock import patch
from api_budget import *
from question_router import local_plan
from rag_core import Passage
from workspace import Workspace

class Provider429(Exception):
    status_code=429
    def __init__(self,retry=None):
        self.response=NS(headers={} if retry is None else {"retry-after":str(retry)})
        super().__init__("private-provider-error")

class Clock:
    def __init__(self):self.now=0
    def clock(self):return self.now
    def wait(self,seconds):self.now+=seconds

class Fake:
    def __init__(self,replies):self.replies=list(replies);self.calls=[];self.chat=NS(completions=NS(create=self.create))
    def create(self,**kw):
        self.calls.append(kw)
        value=self.replies.pop(0)
        if isinstance(value,Exception):raise value
        return value

class BudgetTests(unittest.TestCase):
    def test_short_retry_once(self):
        clock=Clock();gate=SessionGate(clock.clock)
        f=Fake([Provider429(2),"ok",Provider429(1)])
        client=BudgetClient(f,gate,"slot",budget_for(),wait=clock.wait)
        self.assertEqual(client.create(model="openai/gpt-oss-120b"),"ok")
        self.assertEqual(len(f.calls),2)
        self.assertEqual(f.calls[0]["reasoning_effort"],"low")
        self.assertGreaterEqual(clock.now,2)
        with self.assertRaises(RateLimited):client.create(model="openai/gpt-oss-120b")
        self.assertEqual(len(f.calls),3)  # no second retry for this question
    def test_long_retry_after_and_cooldown(self):
        clock=Clock();gate=SessionGate(clock.clock)
        f=Fake([Provider429(90),"ok"])
        c=BudgetClient(f,gate,"slot",budget_for(),wait=clock.wait)
        with self.assertRaises(RateLimited) as ctx:c.create(model="test")
        self.assertIn("2 minutes",rate_message(ctx.exception))
        self.assertEqual(clock.now,0)
        with self.assertRaises(RateLimited):c.create(model="test")
        self.assertEqual(len(f.calls),1)
        clock.wait(91)
        self.assertEqual(c.create(model="test"),"ok")
    def test_unknown_header_no_auto_retry(self):
        f=Fake([Provider429()])
        clock=Clock();c=BudgetClient(f,SessionGate(clock.clock),"slot",budget_for(),wait=clock.wait)
        with self.assertRaises(RateLimited) as ctx:c.create(model="test")
        self.assertIn("Local retry pause",rate_message(ctx.exception))
        self.assertNotIn("private-provider-error",rate_message(ctx.exception))
        self.assertEqual(len(f.calls),1)
    def test_stop_in_retry_wait(self):
        clock=Clock();flag=[False]
        def wait(seconds):clock.wait(seconds);flag[0]=True
        f=Fake([Provider429(1)])
        c=BudgetClient(f,SessionGate(clock.clock),"slot",budget_for(),wait=wait,stop=lambda:flag[0])
        with self.assertRaises(GenerationStopped):c.create(model="test")
        self.assertEqual(len(f.calls),1)
    def test_invalid_retry_after(self):
        for value in ("NaN","inf","unparseable"):
            self.assertIsNone(retry_after(Provider429(value)))
    def test_context_budget_does_not_truncate(self):
        rows=[Passage("x"*1000,"name",i,str(i)) for i in range(10)]
        fast=cap_passages(rows,budget_for());advanced=cap_passages(rows,budget_for("advanced"))
        self.assertLessEqual(len(fast),4)
        self.assertGreater(len(advanced),len(fast))
        self.assertTrue(all(p.text=="x"*1000 for p in fast+advanced))
    def test_cache_eligibility_ttl_isolation(self):
        s={"generation_mode":"fast","language":"English"}
        key=cache_key("What is BNS?","","official",s,"slot")
        self.assertIsNotNone(key)
        self.assertIsNone(cache_key("What is BNS? My salary is unpaid","","official",s,"slot"))
        self.assertIsNone(cache_key("What is BNS?","old question","official",s,"slot"))
        self.assertIsNone(cache_key("What is BNS?","","both",s,"slot"))
        self.assertNotEqual(key,cache_key("What is BNS?","","official",{**s,"language":"Telugu"},"slot"))
        self.assertNotEqual(key,cache_key("What is BNS?","","official",s,"other"))
        clock=Clock();cache=SessionCache(ttl=10,clock=clock.clock)
        row={"status":"done","answer_mode":"source_linked","review_status":"passed","content":"sample [S1]","sources":[{"id":"S1","source":"Public source snapshot"}]}
        cache.put(key,{**row,"review_status":"withheld"})
        self.assertIsNone(cache.get(key))
        cache.put(key,{**row,"sources":[{"private":True}]})
        self.assertIsNone(cache.get(key))
        cache.put(key,row)
        self.assertEqual(cache.get(key)["content"],row["content"])
        self.assertIsNone(SessionCache().get(key))
        clock.wait(11)
        self.assertIsNone(cache.get(key))
    def test_local_plan_and_exact_error(self):
        self.assertEqual(local_plan("What is Python?").intent,"general")
        self.assertEqual(local_plan("What is BNS?").intent,"legal")
        self.assertTrue(is_error_echo("Provider rate limit reached. Wait and try again."))
        self.assertFalse(is_error_echo("What does provider rate limit reached mean?"))

class Provider:
    calls=[]
    fail_review=False
    fail_stream=False
    def __init__(self,**kwargs):self.chat=NS(completions=NS(create=self.create))
    def create(self,**kwargs):
        self.calls.append(kwargs)
        prompt=kwargs["messages"][0]["content"]
        if "search query planner" in prompt:
            return NS(choices=[NS(message=NS(content=json.dumps({"intent":"legal","queries":["BNS"]})))])
        if kwargs["stream"]:
            if self.fail_stream:raise Provider429(60)
            return iter([NS(choices=[NS(delta=NS(content="Test-only public answer [S1]"))])])
        if self.fail_review:raise Provider429(60)
        return NS(choices=[NS(message=NS(content=json.dumps({"status":"pass","issues":[],"claims":[{"claim":"Test claim","sources":["S1"],"verdict":"supported"}]})))])

class WorkspaceBudgetTests(unittest.TestCase):
    def setUp(self):Provider.calls=[];Provider.fail_review=False;Provider.fail_stream=False
    def req(self,w,path,method="GET",body=None):
        return w.dispatch({"id":uuid.uuid4().hex,"path":path,"method":method,"body":body},server_key="testkey")
    def ask(self,w,cid,**settings):
        r=self.req(w,f"/api/chats/{cid}/generate","POST",{"model":"test","question":"What is BNS?","style":"Detailed explanation",**settings})
        self.assertEqual(r["status"],200)
        mid=r["body"]["id"]
        for _ in range(500):
            m=self.req(w,f"/api/chats/{cid}/progress/{mid}")["body"]
            if m["status"]!="generating":return m
            time.sleep(.02)
        self.fail("Response timeout")
    def test_fast_cache_regenerate_advanced(self):
        w=Workspace();cid=self.req(w,"/api/chats","POST")["body"]["id"]
        with patch("workspace.Groq",Provider):
            first=self.ask(w,cid)
            self.assertEqual(first["review_status"],"passed")
            self.assertEqual(len(Provider.calls),2)
            self.assertLessEqual(Provider.calls[0]["max_completion_tokens"],budget_for().draft_tokens)
            self.assertFalse(any("search query planner" in x["messages"][0]["content"] for x in Provider.calls))
            second=self.ask(w,cid)
            self.assertEqual(second["content"],first["content"])
            self.assertIn("Reused",second["notice"])
            self.assertEqual(len(Provider.calls),2)
            self.ask(w,cid,regenerate_id=second["id"])
            self.assertEqual(len(Provider.calls),4)
            self.ask(w,cid,generation_mode="advanced")
            self.assertEqual(len(Provider.calls),7)
    def test_rate_limit_during_review_no_draft_or_new_request_in_cooldown(self):
        w=Workspace();cid=self.req(w,"/api/chats","POST")["body"]["id"];Provider.fail_review=True
        with patch("workspace.Groq",Provider):
            m=self.ask(w,cid)
            self.assertEqual(m["status"],"error")
            self.assertEqual(m["error_code"],"rate_limit")
            self.assertEqual(m["content"],"")
            self.assertEqual(m["sources"],[])
            self.assertEqual(len(Provider.calls),2)
            m=self.ask(w,cid)
            self.assertEqual(m["status"],"error")
            self.assertEqual(len(Provider.calls),2)
    def test_twenty_second_review_retry_preserves_draft(self):
        clock=Clock()
        w=Workspace();w.rate_gate=SessionGate(clock.clock)
        cid=self.req(w,"/api/chats","POST")["body"]["id"]

        class OneRateLimit(Provider):
            def create(self,**kwargs):
                if not kwargs["stream"] and len(self.calls)==1:
                    self.calls.append(kwargs)
                    raise Provider429(20)
                return super().create(**kwargs)

        def client_with_fake_wait(*args,**kwargs):
            kwargs["wait"]=clock.wait
            return BudgetClient(*args,**kwargs)

        with patch("workspace.Groq",OneRateLimit),patch("workspace.BudgetClient",client_with_fake_wait):
            m=self.ask(w,cid)
            self.assertEqual(m["status"],"done")
            self.assertEqual(m["review_status"],"passed")
            self.assertIn("Test-only public answer",m["content"])
            self.assertEqual(len(Provider.calls),3)
            self.assertEqual(sum(1 for c in Provider.calls if c["stream"]),1)
            self.assertGreaterEqual(clock.now,20)
    def test_current_pasted_rate_error_zero_calls(self):
        w=Workspace();cid=self.req(w,"/api/chats","POST")["body"]["id"]
        with patch("workspace.Groq",Provider):
            m=self.ask(w,cid,question=rate_message(Provider429(20)))
            self.assertEqual(m["status"],"error")
            self.assertEqual(m["error_code"],"error_echo")
            self.assertEqual(Provider.calls,[])
    def test_pasted_rate_error_zero_calls(self):
        w=Workspace();cid=self.req(w,"/api/chats","POST")["body"]["id"]
        with patch("workspace.Groq",Provider):
            m=self.ask(w,cid,question="Provider rate limit reached. Wait and try again.")
            self.assertEqual(m["status"],"error")
            self.assertEqual(m["content"],"")
            self.assertIn("not a legal question",m["error"])
            self.assertEqual(Provider.calls,[])
    def test_long_delay_generation_no_retry(self):
        w=Workspace();cid=self.req(w,"/api/chats","POST")["body"]["id"];Provider.fail_stream=True
        with patch("workspace.Groq",Provider):
            m=self.ask(w,cid)
            self.assertEqual(m["status"],"error")
            self.assertIn("429",m["error"])
            self.assertEqual(len(Provider.calls),1)

if __name__=="__main__":unittest.main()
