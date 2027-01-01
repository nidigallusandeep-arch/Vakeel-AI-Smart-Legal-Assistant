"""Public, content-free metrics for one answer, not quality/accuracy scores."""
from __future__ import annotations
import time

STAGES = ("planning", "retrieval", "generation", "review", "revision", "cooldown", "local", "cache")
STAGE_NAMES = {
    "planning":"Understand question", "retrieval":"Retrieve evidence",
    "generation":"Generate draft", "review":"Check answer",
    "revision":"Revise answer", "cooldown":"Provider cooldown",
    "local":"Read source", "cache":"Reuse reviewed answer",
}

def detect_stage(text):
    low=text.casefold()
    if "rate limit" in low or "cooldown" in low:return "cooldown"
    if "revising" in low:return "revision"
    if "checking" in low and ("quality" in low or "legal claims" in low):return "review"
    if "drafting" in low or "generating" in low:return "generation"
    if "retrieving" in low:return "retrieval"
    if "statutory definition" in low:return "local"
    if "cache" in low:return "cache"
    return "planning"

class TurnMetrics:
    def __init__(self,mode="fast",clock=time.monotonic):
        self.clock=clock;self.started=clock();self.step_started=self.started
        self.stage=None;self.completed=[];self.data={
            "mode": mode,"provider_requests":0,"retrieved_passages":0,
            "cited_passages":0,"context_characters":0,"draft_characters":0,
            "first_text_ms":None,"engine":"","route":"","outcome":"generating","review_status":"",
        }
    def enter(self,stage):
        if stage not in STAGES or stage==self.stage:return
        now=self.clock()
        if self.stage:self.completed.append({"stage":self.stage,"label":STAGE_NAMES[self.stage],
                                             "elapsed_ms":max(0,round((now-self.step_started)*1000))})
        self.stage=stage;self.step_started=now
    def first_text(self):
        if self.data["first_text_ms"] is None:
            self.data["first_text_ms"]=max(0,round((self.clock()-self.started)*1000))
    def request(self):
        self.data["provider_requests"]+=1
    def snapshot(self,finished=False):
        now=self.clock()
        steps=[dict(s) for s in self.completed]
        if self.stage:steps.append({"stage":self.stage,"label":STAGE_NAMES[self.stage],
                        "elapsed_ms":max(0,round((now-self.step_started)*1000))})
        return {**self.data,"stage":None if finished else self.stage,
                "elapsed_ms":max(0,round((now-self.started)*1000)),"steps":steps[-20:]}
