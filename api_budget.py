"""Session-scoped API budgeting; never bypass a provider's rate limits."""
from __future__ import annotations
from dataclasses import dataclass
from collections import OrderedDict
from types import SimpleNamespace
from email.utils import parsedate_to_datetime
import copy
import hashlib
import math
import re
import threading
import time

@dataclass(frozen=True)
class Budget:
    mode: str
    max_passages: int
    context_chars: int
    draft_tokens: int
    review_tokens: int
    planner_tokens: int

def budget_for(value="fast"):
    if value=="advanced":return Budget("advanced",10,10000,3000,2200,700)
    return Budget("fast",4,5700,1400,1200,0)

def cap_passages(passages,budget):
    # Preserve complete retrieved excerpts, not partial statutory sentences.
    out=[];size=0
    for p in passages:
        cost=len(p.text)+len(p.title)+len(p.url)+len(p.jurisdiction)+150
        if size+cost>budget.context_chars:continue
        out.append(p);size+=cost
        if len(out)>=budget.max_passages:break
    return out

class RateLimited(Exception):
    status_code=429
    def __init__(self,seconds=None,known=False):
        self.seconds=seconds;self.known=known
        super().__init__("Groq rate limit reached.")

class GenerationStopped(Exception):
    pass

def retry_after(exc,wall=time.time):
    """Read only a sanitized Retry-After header, never raw provider error text."""
    if isinstance(exc,RateLimited):return exc.seconds if exc.known else None
    try:
        headers=exc.response.headers
        value=headers.get("retry-after")
        if value is None:value=headers.get("Retry-After")
        if value is None:return None
        try:seconds=float(value)
        except (ValueError,TypeError):seconds=parsedate_to_datetime(value).timestamp()-wall()
        if not math.isfinite(seconds):return None
        return max(0,seconds)
    except Exception:return None

def rate_message(exc):
    delay=retry_after(exc)
    if delay is None:
        pause=f" Local retry pause: about {math.ceil(exc.seconds)} seconds." if isinstance(exc,RateLimited) and exc.seconds is not None else ""
        return "Groq API rate limit reached (429). Wait before retrying; check your account's token and request limits in Groq Console."+pause
    seconds=max(1,math.ceil(delay))
    label=f"{seconds} seconds" if seconds<60 else f"{math.ceil(seconds/60)} minutes"
    return f"Groq API rate limit reached (429). Provider retry time: about {label}. If the quota is daily, wait for its reset."

def is_rate_limit(exc):return getattr(exc,"status_code",None)==429

def key_fingerprint(key,model):
    return hashlib.sha256((key+"\0"+model).encode()).hexdigest()

class SessionGate:
    """Best-effort per-session cooldown; quotas are still organization-wide."""
    def __init__(self,clock=time.monotonic):
        self.clock=clock;self.lock=threading.RLock();self.entries=OrderedDict()
    def block(self,slot,seconds,known):
        with self.lock:
            end=self.clock()+max(1,seconds)
            old=self.entries.get(slot)
            if old and old[0]>end:return
            self.entries[slot]=(end,known);self.entries.move_to_end(slot)
            while len(self.entries)>32:self.entries.popitem(last=False)
    def check(self,slot):
        with self.lock:
            row=self.entries.get(slot)
            if row:
                remaining=row[0]-self.clock()
                if remaining>0:raise RateLimited(remaining,row[1])
                del self.entries[slot]

# Honor short provider-specified waits, including the observed ~20 second
# rate limit. A single retry per answer keeps latency and requests bounded.
MAX_AUTO_RETRY_SECONDS = 30
RETRY_BUFFER_SECONDS = 0.5

class BudgetClient:
    """Wrap chat completions only, with one total short 429 retry per answer.

    No retry after a stream starts; no retry of daily/long-delay limits; do
    not rotate API keys or switch models to bypass quota. A failed review
    remains a failed review.
    """
    def __init__(self,client,gate,slot,budget,*,stop=lambda:False,wait=time.sleep,phase=lambda _:None):
        self.delegate=client;self.gate=gate;self.slot=slot;self.budget=budget
        self.stop=stop;self.wait=wait;self.phase=phase;self.retry_used=False
        self.chat=SimpleNamespace(completions=SimpleNamespace(create=self.create))
    def create(self,**kwargs):
        if self.stop():raise GenerationStopped()
        self.gate.check(self.slot)
        # Request reasoning limits only for models whose API supports it.
        if kwargs.get("model") in ("openai/gpt-oss-120b","openai/gpt-oss-20b"):
            kwargs.setdefault("reasoning_effort","low" if self.budget.mode=="fast" else "medium")
        while True:
            try:
                response=self.delegate.chat.completions.create(**kwargs)
                return response
            except Exception as exc:
                if not is_rate_limit(exc):raise
                delay=retry_after(exc)
                # Unknown limits: report honestly, apply a local short pause.
                pause=max(1.0,delay if delay is not None else 15)
                self.gate.block(self.slot,pause,delay is not None)
                if self.stop():raise GenerationStopped() from None
                if self.retry_used or delay is None or pause>MAX_AUTO_RETRY_SECONDS:
                    raise RateLimited(pause,delay is not None) from None
                self.retry_used=True
                self.phase(f"Rate limit · retrying once in {math.ceil(pause)}s…")
                self.wait(pause+RETRY_BUFFER_SECONDS)
                if self.stop():raise GenerationStopped() from None
                self.gate.check(self.slot)

# Exact pasted UI error, not a genuine question about API limitations.
_ERROR_ECHO=re.compile(r"^(?:provider rate limit reached\.?(?: wait and try again\.)?|groq rate limit reached\.?(?: wait briefly and retry\.)?)$",re.I)
_CURRENT_ERROR_ECHO = re.compile(
    r"Groq API rate limit reached \(429\)\. (?:"
    r"Provider retry time: about \d+ (?:seconds|minutes)\. If the quota is daily, wait for its reset\."
    r"|Wait before retrying; check your account's token and request limits in Groq Console\."
    r"(?: Local retry pause: about \d+ seconds\.)?)",
    re.I,
)
def is_error_echo(question):
    value=question.strip()
    return bool(_ERROR_ECHO.fullmatch(value) or _CURRENT_ERROR_ECHO.fullmatch(value))
ERROR_ECHO_MESSAGE="This is a provider error, not a legal question. Wait for your Groq quota to reset, then use Regenerate on your original question."

# Only clearly generic, public-source legal definitions: don't cache user facts,
# names, dates, uploads, follow-ups, legal disputes or current-law questions.
_PUBLIC_DEFINITION=re.compile(r"^(?:what is|define|explain) (?:the )?(?:bns|bnss|bsa|rti|rera|indian constitution|fundamental rights|consumer protection act|right to information act|legal aid|bail|domestic violence act|indian contract act|code on wages|industrial relations code|digital personal data protection act)[?!.]?$",re.I)
def cache_key(question,prior,source_mode,settings,slot):
    if prior or source_mode!="official" or not _PUBLIC_DEFINITION.fullmatch(question.strip()):return None
    return (slot,question.strip(),settings.get("language","English"),settings.get("style","Simple explanation"),
            settings.get("generation_mode","fast"),settings.get("mode","fast"),settings.get("top_k",3),
            bool(settings.get("allow_general",True)),bool(settings.get("voice_mode",False)))

class SessionCache:
    def __init__(self,ttl=600,capacity=24,clock=time.monotonic):
        self.ttl=ttl;self.capacity=capacity;self.clock=clock;self.data=OrderedDict()
        self.lock=threading.RLock()
    def get(self,key):
        if key is None:return None
        with self.lock:
            row=self.data.get(key)
            if not row:return None
            if self.clock()-row[0]>=self.ttl:
                del self.data[key];return None
            self.data.move_to_end(key)
            return copy.deepcopy(row[1])
    def put(self,key,value):
        if key is None:return
        if value.get("status")!="done" or value.get("review_status") not in ("passed","revised") or value.get("answer_mode")!="source_linked" or not value.get("sources") or value.get("error"):
            return
        if any(x.get("source")=="Private upload" or x.get("private") for x in value["sources"]):return
        with self.lock:
            # Store only public answer fields; not identifiers or request metadata.
            fields=("content","sources","review_status","answer_mode","engine")
            saved={k:copy.deepcopy(value[k]) for k in fields if k in value}
            self.data[key]=(self.clock(),saved);self.data.move_to_end(key)
            while len(self.data)>self.capacity:self.data.popitem(last=False)
