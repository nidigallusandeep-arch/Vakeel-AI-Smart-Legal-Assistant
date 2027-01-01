"""Per-Streamlit-session request dispatcher. No browser-facing API socket."""
from __future__ import annotations
import base64
import copy
import functools
import re
import threading
import time
import uuid
from pathlib import Path

from groq import Groq
import httpx
from collections import deque
from speech_core import synthesize
from gemini_core import GeminiClient, DEFAULT_MODEL, DEFAULT_TTS, DEFAULT_TRANSCRIBE, transcribe as gemini_transcribe, synthesize as gemini_speech, model_id
from turn_metrics import TurnMetrics, detect_stage
from answer_review import review_answer, review_notice, ReviewResult, rule_issues
from question_router import plan_question, local_plan, retrieve_planned, legal_hint
from reference_fallback import fallback_answer
from source_definitions import eligible, definition_answer
from constitution_outline import is_overview
from evidence_focus import consumer_rights_question
from statute_overviews import is_relief_overview
from api_budget import (budget_for, cap_passages, SessionGate, SessionCache, BudgetClient,
                        key_fingerprint, cache_key, is_rate_limit, rate_message, retry_after,
                        RateLimited, GenerationStopped, is_error_echo, ERROR_ECHO_MESSAGE)
from rag_core import BM25Index, SemanticIndex, load_public, parse_pdf, retrieve, merge_results, make_messages, citations, topic_context, normalize_citations, final_answer_guard

ROOT=Path(__file__).resolve().parent
CORPUS=ROOT/"data"/"Vakeel_AI_Lightweight_RAG_Dataset.zip"
ID=re.compile(r"^[a-f0-9]{32}$")

@functools.lru_cache(maxsize=1)
def public_index():
    return BM25Index(load_public(CORPUS))

@functools.lru_cache(maxsize=1)
def optional_semantic():
    return SemanticIndex(public_index().passages)

def message(role,content="",status="done"):
    return {"id":uuid.uuid4().hex,"role":role,"content":content,"status":status,"sources":[],"error":"","answer_mode":""}

def provider_error(e,provider="groq"):
    name="Gemini" if provider=="gemini" else "Groq"
    status=getattr(e,"status_code",None)
    if status in (401,403):return f"{name} rejected the API key or access. Check Settings." if provider=="gemini" else "Groq rejected the API key. Check Settings."
    if status==429:return rate_message(e,provider)
    if isinstance(e,httpx.TimeoutException):return f"{name} response timed out. Try a shorter question or retry when the provider is responsive."
    if status==404:return "The selected model is unavailable. Choose a valid model."
    if status in (400,422):return "Provider rejected the request. Check the model and input."
    if isinstance(e,ValueError) and (str(e).startswith("Response budget exceeded;") or str(e) in ("Add your Groq API key in Settings.","Add your Gemini API key in Settings.")):return str(e)
    return "Request failed ("+type(e).__name__+"). Check your connection and settings."

def greeting_answer(question,language):
    if question.strip().casefold().rstrip("!.?") not in ("hi","hello","hey","good morning","good evening","హాయ్","హలో","నమస్కారం","नमस्ते","नमस्कार"):
        return ""
    return {"Telugu":"నమస్కారం! మీకు ఎలా సహాయం చేయగలను?","Hindi":"नमस्ते! मैं आपकी कैसे मदद कर सकता हूँ?","English + Telugu":"Hello! నమస్కారం! మీకు ఎలా సహాయం చేయగలను?"}.get(language,"Hello! How can I help you today?")

_GENERAL_FAST = re.compile(
    r"(?:what is|define|explain) (?:a |an |the )?"
    r"(?:python(?: programming)?|machine learning|deep learning|data science|"
    r"artificial intelligence|generative ai|sql|numpy|pandas|confusion matrix|"
    r"photosynthesis|solar system|computer programming|javascript|html|css)"
    r"[?!.]?",re.I)

def quick_general_eligible(question,prior,settings,plan,passages):
    # Conservative optimization. The full review still applies to legal,
    # uncertain, multi-part, follow-up, personal, and uploaded-document queries.
    return bool(settings.get("provider")=="gemini" and settings.get("generation_mode")=="fast"
        and settings.get("workspace_mode","chat")=="chat"
        and settings.get("source_mode","official")=="official"
        and settings.get("allow_general",True) and not passages and not prior
        and plan.intent=="general" and not legal_hint(question)
        and _GENERAL_FAST.fullmatch(" ".join(question.strip().split())))


class Workspace:
    def __init__(self):
        self.lock=threading.RLock()
        self.chats={}
        self.jobs={}
        self.private=None
        self.private_count=0
        self.owner=None
        self.speech_requests=deque()
        self.rate_gate=SessionGate()
        self.answer_cache=SessionCache()

    def knowledge(self,mode="fast",source_mode="auto"):
        with self.lock:
            private_selected=self.private is not None and source_mode in ("auto","private","both")
            public_selected=source_mode=="both" or not private_selected
            public=public_index().passages if public_selected else []
            private=self.private.passages if private_selected else []
            return {"ready":True,"documents":len({p.source_id for p in public})+(self.private_count if private_selected else 0),
                    "chunks":len(public)+len(private),
                    "engine":"Multi-query BM25" if mode=="fast" else "Multi-query hybrid · optional FAISS",
                    "dataset":("Official + uploaded PDFs" if private_selected and public_selected else "Uploaded PDFs (private session)" if private_selected else "Indian legal references"),
                    "private":private_selected,"uploaded_documents":self.private_count}

    def catalogue(self):
        """Only source metadata. Uploaded documents remain session-local."""
        with self.lock:
            rows={}
            for p in public_index().passages + (self.private.passages if self.private else []):
                row=rows.setdefault(p.source_id,{"id":p.source_id,"name":p.title,"category":p.category,
                     "url":p.url if not p.private and p.url.startswith("https://") else "",
                     "private":p.private,"pages":set(),"passages":0})
                row["pages"].add(p.page)
                row["passages"]+=1
            return sorted([{**r,"pages":len(r["pages"])} for r in rows.values()],key=lambda r:(not r["private"],r["name"].casefold()))


    def list_chats(self):
        with self.lock:
            return [{"id":k,"title":v["title"],"pinned":bool(v.get("pinned"))} for k,v in sorted(self.chats.items(),key=lambda item:(bool(item[1].get("pinned")),item[1]["updated"]),reverse=True)]

    def _generation(self,cid,mid,question,prior,settings,key,private_index,stop):
        passages=[]
        notices=[]
        provider=settings.get("provider","groq")
        provider_name="Gemini" if provider=="gemini" else "Groq"
        slot=key_fingerprint(key,("gemini:" if provider=="gemini" else "")+settings["model"])
        memo=None
        metrics=TurnMetrics(settings.get("generation_mode","fast"))
        metrics.data["provider"]=provider_name
        def update_metrics():
            with self.lock:self._find(cid,mid)["metrics"]=metrics.snapshot()
        def phase(text):
            metrics.enter(detect_stage(text))
            with self.lock:
                m=self._find(cid,mid);m["phase"]=text;m["metrics"]=metrics.snapshot()
                # A provider retry countdown is a real wait, not fabricated progress.
                match=re.search(r"retrying once in (\d+)s",text)
                if match:m["wait_until"]=time.time()+int(match.group(1))
                else:m.pop("wait_until",None)
        def request_started():
            metrics.request()
            # Restore the actual stage after a cooldown expires.
            if metrics.stage=="cooldown":
                metrics.enter(last_work_stage[0])
                with self.lock:
                    m=self._find(cid,mid);m.pop("wait_until",None);m["phase"]="Retrying provider request…"
            update_metrics()
        last_work_stage=["planning"]
        def provider_phase(text):
            if metrics.stage!="cooldown" and metrics.stage:last_work_stage[0]=metrics.stage
            phase(text)
        try:
            mode=settings.get("mode","fast")
            language=settings.get("language","English")
            if language not in ("English","Telugu","Hindi","English + Telugu"):language="English"
            source_mode=settings.get("source_mode","official")
            engine="BM25 + statute matching"
            budget=budget_for(settings.get("generation_mode","fast"))
            memo=cache_key(question,prior,source_mode,settings,slot)
            if is_error_echo(question):
                with self.lock:
                    m=self._find(cid,mid);m["error"]=ERROR_ECHO_MESSAGE;m["status"]="error";m["error_code"]="error_echo"
                return
            greeting=greeting_answer(question,language)
            if greeting:
                with self.lock:
                    if not stop.is_set():
                        metrics.data.update(route="greeting",provider="Local")
                        self._find(cid,mid).update(content=greeting,answer_mode="general",review_status="local")
                return
            if eligible(question,prior,settings):
                phase("Finding the statutory definition…")
                direct=definition_answer(public_index().passages,question,prior,settings)
                if direct:
                    text,refs=direct
                    with self.lock:
                        if stop.is_set():return
                        m=self._find(cid,mid)
                        metrics.data.update(route="local source",provider="Local",retrieved_passages=len(refs),cited_passages=len(refs),engine="Local statutory definition")
                        m.update(content=text,answer_mode="source_linked",review_status="source_definition",
                                 engine="Local statutory definition",notice=f"Source-backed definition · No {provider_name} request used.")
                        m["sources"]=[{"id":r["id"],"name":r["title"],"page":r["page"],"heading":r["jurisdiction"],
                                       "source":"Public source snapshot","text":r["text"],"url":r["url"]} for r in refs]
                    return
            if not key:
                raise ValueError(f"Add your {provider_name} API key in Settings.")
            if not settings.get("regenerate_id"):
                cached=self.answer_cache.get(memo)
                if cached and not stop.is_set():
                    with self.lock:
                        if stop.is_set():return
                        metrics.enter("cache");metrics.data.update(route="answer cache",retrieved_passages=0,cited_passages=len(cached.get("sources",[])),engine="Session cache")
                        m=self._find(cid,mid);m.update(cached)
                        m["notice"]="Reused a recently reviewed public answer from this session. Regenerate to request a fresh answer."
                    return
            if stop.is_set():return
            self.rate_gate.check(slot)
            delegate=GeminiClient(key,thinking_level="low",fast_mode=budget.mode=="fast") if provider=="gemini" else Groq(api_key=key,timeout=90,max_retries=0)
            client=BudgetClient(delegate,self.rate_gate,slot,budget,
                                stop=stop.is_set,wait=stop.wait,phase=provider_phase,on_request=request_started,
                                max_retry_wait=0 if settings.get("wait_for_quota") is False else (5 if provider=="gemini" and budget.mode=="fast" else (30 if settings.get("wait_for_quota") is True else 10)))
            phase("Understanding your question…")
            if budget.mode=="advanced":
                plan=plan_question(client,settings["model"],question,prior or "",max_tokens=budget.planner_tokens)
                if not plan.planned:notices.append("Query planning unavailable; used local retrieval rules.")
            else:
                plan=local_plan(question,prior or "")
            metrics.data["route"]=plan.intent
            if stop.is_set():return
            phase("Retrieving relevant evidence…")
            sem=None
            if mode=="hybrid" and plan.intent!="general" and source_mode in ("official","both"):
                try:sem=optional_semantic();engine="FAISS + BM25"
                except Exception:notices.append("Semantic model unavailable; used BM25 for retrieval.")
            k=min(budget.max_passages,max(3,int(settings.get("top_k",3))))
            pub=[];priv=[]
            if source_mode in ("official","both") and plan.intent!="general":
                pub=retrieve_planned(public_index(),question,prior,plan,sem,k=k)
            if stop.is_set():return
            if source_mode in ("private","both") and private_index and plan.intent!="general":
                psem=None
                if mode=="hybrid":
                    try:psem=SemanticIndex(private_index.passages,sem.model if sem else None)
                    except Exception:notices.append("Used keyword search for uploaded PDFs.")
                priv=retrieve_planned(private_index,question,prior,plan,psem,k=k)
            selected=merge_results(pub,priv,k=k)
            passages=cap_passages(selected,budget)
            metrics.data.update(retrieved_passages=len(passages),context_characters=sum(len(p.text) for p in passages),engine=engine)
            update_metrics()
            if len(passages)<len(selected):notices.append("Evidence limited by the context budget. Use Advanced mode for more excerpts.")
            allow_general=bool(settings.get("allow_general",True))
            if stop.is_set():return
            if not passages and not allow_general:
                text={"English":"No supporting material was found. Try a more specific legal question or upload a relevant PDF.","Telugu":"సంబంధిత ఆధార పత్రం కనుగొనబడలేదు. మరింత నిర్దిష్టమైన ప్రశ్న అడగండి.","Hindi":"संबंधित स्रोत नहीं मिला। अधिक विशिष्ट प्रश्न पूछें।","English + Telugu":"No supporting material was found. సంబంధిత ఆధార పత్రం కనుగొనబడలేదు."}.get(language,"No supporting material was found.")
                with self.lock:
                    m=self._find(cid,mid);m["content"]=text;m["answer_mode"]="strict"
                return
            phase("Drafting your answer…")
            style=settings.get("style","Simple explanation")
            voice_mode=settings.get("voice_mode") is True
            messages=make_messages(
                question,passages,language,style,prior or "",allow_general,voice_mode=voice_mode,plan_intent=plan.intent,compact=budget.mode=="fast")
            if settings.get("workspace_mode")=="research" and not voice_mode:
                messages[0]["content"]+="\nResearch mode: structure the answer as a useful report with summary, sourced findings, practical checklist and unresolved questions when appropriate. Never claim you searched the live web or performed actions. Distinguish evidence from suggestions."
            stream=client.chat.completions.create(model=settings["model"],messages=messages,
                temperature=.2,stream=True,max_completion_tokens=budget.draft_tokens)
            # Only explicitly non-legal general chat gets a live draft preview.
            # It never becomes stored answer content until review succeeds.
            live_general=(allow_general and plan.intent=="general" and not passages
                          and not legal_hint(question,prior or "") and local_plan(question,prior or "").intent=="general" and source_mode=="official")
            draft=[];size=0;last_progress=time.monotonic()
            try:
                for event in stream:
                    if stop.is_set():break
                    if event.choices:
                        if getattr(event.choices[0],"finish_reason",None)=="length":raise ValueError("Response budget exceeded; use Advanced mode or a shorter question.")
                        token=event.choices[0].delta.content
                        if token:
                            metrics.first_text()
                            draft.append(token);size+=len(token)
                            metrics.data["draft_characters"]=size
                            now=time.monotonic()
                            if live_general:
                                with self.lock:self._find(cid,mid)["preview"]="".join(draft)
                            if now-last_progress>=0.35:
                                phase(("Generating general answer live…" if live_general else f"Drafting live · {size:,} characters received; checking before display…"))
                                last_progress=now
                            if size>20000:raise ValueError("Response budget exceeded; use Advanced mode or a shorter question.")
            finally:
                close=getattr(stream,"close",None)
                if close:close()
            # A legal candidate is never exposed before review. General
            # previews are explicitly marked unreviewed and cannot be read aloud.
            if stop.is_set():return
            candidate="".join(draft)
            if (quick_general_eligible(question,prior,settings,plan,passages)
                and not legal_hint(candidate) and not rule_issues(candidate,question,prior,passages,language,allow_uncited=True)):
                phase("Checking answer quality locally…")
                reviewed=ReviewResult(candidate,"local_check",0,0)
            else:
                reviewed=review_answer(client,settings["model"],question,passages,language,style,prior or "",
                                   candidate,allow_general=allow_general,voice_mode=voice_mode,
                                   should_stop=stop.is_set,phase=phase,plan_intent=plan.intent,review_tokens=budget.review_tokens,draft_tokens=budget.draft_tokens,compact=budget.mode=="fast")
            if stop.is_set() or reviewed.status=="stopped":return
            notices.append(review_notice(reviewed.status))
            text=reviewed.text
            reason=reviewed.reason
            refs=[]
            if reviewed.status=="withheld":
                # No reuse of rejected model statements. References are labeled
                # as candidate passages, never as citations of a legal answer.
                text,refs=fallback_answer(question,passages if plan.intent!="general" else [],language,reason)
                answer_mode="reference_only" if refs else "withheld"
            else:
                text=normalize_citations(text,passages)
                if not text.strip():raise RuntimeError("Empty response")
                text,rejected=final_answer_guard(text,question,prior,language)
                if rejected:
                    notices.append("Unrelated generated material was blocked; regenerate to retry.")
                    text,refs=fallback_answer(question,passages,language,"unsupported_claims")
                    answer_mode="reference_only" if refs else "withheld"
                else:
                    refs=citations(text,passages)
                    answer_mode="source_linked" if refs else (("general" if plan.intent=="general" else "limited") if allow_general else "strict")
            with self.lock:
                if stop.is_set():return
                m=self._find(cid,mid)
                m["content"]=text
                m["review_status"]="withheld" if answer_mode in ("reference_only","withheld") else reviewed.status
                m["review_reason"]=reason
                m["sources"]=[{"id":r["id"],"name":r["title"],"page":r["page"],"heading":r["jurisdiction"],"source":"Private upload" if r["private"] else "Public source snapshot","text":r["text"],"url":r["url"]} for r in refs]
                m["answer_mode"]=answer_mode
                m["engine"]=engine
                if notices:m["notice"]=" ".join(notices)
        except GenerationStopped:
            return
        except Exception as e:
            if stop.is_set():return
            if is_rate_limit(e) and not isinstance(e,RateLimited):
                delay=retry_after(e);self.rate_gate.block(slot,delay if delay is not None else 15,delay is not None)
            # During provider cooldown, a narrow educational overview can
            # still show the actual public reference, not the rejected draft.
            # Never send another request, use a different model, or claim a
            # substantive verified legal conclusion. Other requests stay errors.
            fallback_text="";fallback_refs=[]
            if (is_rate_limit(e) and settings.get("source_mode","official")=="official" and not prior
                and (is_overview(question) or consumer_rights_question(question) or is_relief_overview(question))):
                try:
                    local_rows=retrieve_planned(public_index(),question,"",local_plan(question),k=3)
                    fallback_text,fallback_refs=fallback_answer(question,local_rows,language,"provider_rate_limit")
                except Exception:
                    fallback_text="";fallback_refs=[]
            with self.lock:
                if stop.is_set():return
                m=self._find(cid,mid);m["content"]=fallback_text;m["error"]=provider_error(e,provider);m["status"]="error"
                m["sources"]=[{"id":r["id"],"name":r["title"],"page":r["page"],"heading":r["jurisdiction"],
                               "source":"Public source snapshot","text":r["text"],"url":r["url"]} for r in fallback_refs]
                if fallback_refs:m["answer_mode"]="reference_only"
                if is_rate_limit(e):
                    m["error_code"]="rate_limit"
                    delay=retry_after(e)
                    m["retry_at"]=time.time()+max(1,delay if delay is not None else 15)

        finally:
            with self.lock:
                m=self._find(cid,mid)
                m.pop("preview",None);m.pop("wait_until",None)
                if m["status"]=="generating":m["status"]="stopped" if stop.is_set() else "done"
                metrics.data.update(outcome=m["status"],cited_passages=len(m.get("sources",[])),
                                    review_status=m.get("review_status",""))
                if m.get("answer_mode")=="reference_only":
                    metrics.data["cited_passages"]=0
                    metrics.data["reference_passages"]=len(m.get("sources",[]))
                m["metrics"]=metrics.snapshot(finished=True)
                if not stop.is_set() and not m.get("notice","").startswith("Reused a recently reviewed"):
                    self.answer_cache.put(memo,m)
                self.jobs.pop(cid,None)
                self.chats[cid]["updated"]=time.time()

    def _find(self,cid,mid):
        return next(m for m in self.chats[cid]["messages"] if m["id"]==mid)

    def start(self,cid,body,server_key,default_model,gemini_key="",gemini_model=DEFAULT_MODEL):
        provider=body.get("provider","gemini" if gemini_key else "groq")
        if provider not in ("gemini","groq"):raise ValueError("Invalid AI provider.")
        provider_name="Gemini" if provider=="gemini" else "Groq"
        key=str(body.get("api_key") or (gemini_key if provider=="gemini" else server_key)).strip()
        if len(key)>500:raise ValueError("Invalid API key.")
        model=str(body.get("model") or (gemini_model if provider=="gemini" else default_model)).strip()[:200]
        if provider=="gemini":model_id(model)
        if not model:raise ValueError("Select a model.")
        source_mode=body.get("source_mode","official")
        if source_mode not in ("official","private","both"):raise ValueError("Invalid knowledge source.")
        if source_mode!="official" and (not body.get("private_consent") or self.private is None):
            raise ValueError(f"Upload documents and allow relevant text to be sent to {provider_name}, or select official sources.")
        with self.lock:
            if self.jobs:raise ValueError("Finish or stop the current response first.")
            chat=self.chats[cid]
            messages=chat["messages"]
            q=str(body.get("question","")).strip()
            edit=body.get("edit_id");regen=body.get("regenerate_id")
            if edit or regen:
                target=next((i for i,m in enumerate(messages) if m["id"]==(edit or regen)),None)
                if target is None:raise ValueError("Message no longer exists.")
                if regen:
                    if messages[target]["role"]!="assistant" or target==0:raise ValueError("Invalid regenerate request.")
                    q=messages[target-1]["content"];target-=1
                elif messages[target]["role"]!="user":raise ValueError("Invalid edit request.")
                if not q or len(q)>4000:raise ValueError("Enter a question under 4,000 characters.")
            else:
                target=len(messages)
            if not q or len(q)>4000:raise ValueError("Enter a question under 4,000 characters.")
            prior=topic_context(messages[:target],q)
            settings={k:v for k,v in body.items() if k!="api_key"};settings["model"]=model;settings["provider"]=provider
            settings["generation_mode"]=budget_for(body.get("generation_mode","fast")).mode
            if not key and not eligible(q,prior,settings) and not greeting_answer(q,settings.get("language","English")):
                raise ValueError(f"Add your {provider_name} API key in Settings.")
            del messages[target:]
            messages.append(message("user",q))
            m=message("assistant",status="generating");m["started_at"]=time.time();messages.append(m)
            if chat["title"]=="New conversation":chat["title"]=q[:80]
            chat["updated"]=time.time()
            stop=threading.Event();self.jobs[cid]=stop
            thread=threading.Thread(target=self._generation,args=(cid,m["id"],q,prior,settings,key,self.private,stop),daemon=True)
            thread.start()
            return {"id":m["id"]}

    def dispatch(self,event,server_key="",default_model="openai/gpt-oss-120b",azure_key="",azure_region="",gemini_key="",gemini_model=DEFAULT_MODEL,gemini_tts_model=DEFAULT_TTS,gemini_transcribe_model=DEFAULT_TRANSCRIBE):
        rid=str(event.get("id",""))[:100]
        def reply(status,body):return {"id":rid,"status":status,"body":body}
        try:
            if not ID.fullmatch(rid):return reply(400,{"detail":"Invalid request."})
            from urllib.parse import urlsplit,parse_qs
            parts=urlsplit(str(event.get("path","")))
            if parts.scheme or parts.netloc or parts.fragment or len(parts.path)>200: return reply(403,{"detail":"Unsupported request."})
            path=parts.path;method=str(event.get("method","GET"));body=event.get("body") or {}
            if not isinstance(body,dict):raise ValueError("Invalid body.")
            if path=="/api/state" and method=="GET":
                return reply(200,{"chats":self.list_chats(),"server_key":bool(server_key),"server_keys":{"groq":bool(server_key),"gemini":bool(gemini_key)},"default_models":{"groq":default_model,"gemini":gemini_model},"azure_voice":bool(azure_key and azure_region),"default_model":default_model,"knowledge":self.knowledge(parse_qs(parts.query).get("mode",["fast"])[0],parse_qs(parts.query).get("source_mode",["auto"])[0])})
            if path=="/api/catalog" and method=="GET":return reply(200,{"documents":self.catalogue()})
            if path=="/api/chats" and method=="POST":
                with self.lock:
                    cid=uuid.uuid4().hex;self.chats[cid]={"id":cid,"title":"New conversation","messages":[],"updated":time.time()}
                return reply(200,{"id":cid})
            if path=="/api/chats" and method=="GET":return reply(200,self.list_chats())
            if path=="/api/library" and method=="POST":
                with self.lock:
                    if self.jobs:raise ValueError("Stop the current response first.")
                files=event.get("files") or []
                if not 1<=len(files)<=4:raise ValueError("Select one to four text-based PDFs.")
                if not all(isinstance(f,dict) for f in files):raise ValueError("Invalid files.")
                if sum(len(str(f.get("data",""))) for f in files)>8*1024*1024*4//3+40:raise ValueError("Upload limit is 8 MB total.")
                docs=[]
                total=0
                for f in files:
                    raw=base64.b64decode(f["data"],validate=True);total+=len(raw)
                    if total>8*1024*1024:raise ValueError("Upload limit is 8 MB total.")
                    name=str(f.get("name","document.pdf"))
                    if not name.lower().endswith(".pdf"):raise ValueError("Upload text-based PDFs only.")
                    docs.extend(parse_pdf(name,raw))
                with self.lock:
                    if self.jobs:raise ValueError("Stop the current response first.")
                    self.private=BM25Index(docs);self.private_count=len(files)
                return reply(200,self.knowledge())
            if path=="/api/library/reset" and method=="POST":
                with self.lock:
                    if self.jobs:raise ValueError("Stop the current response first.")
                    self.private=None;self.private_count=0
                return reply(200,self.knowledge())
            if path=="/api/speech" and method=="POST":
                if body.get("consent") is not True:raise ValueError("Hosted speech consent is required.")
                provider=body.get("provider")
                text=body.get("text")
                if provider not in ("groq","azure","gemini") or not isinstance(text,str) or not text.strip() or len(text)>1000:
                    raise ValueError("Invalid speech request.")
                key=str(body.get("api_key") or (gemini_key if provider=="gemini" else server_key)).strip()
                if len(key)>500:raise ValueError("Invalid API key.")
                with self.lock:
                    now=time.monotonic()
                    while self.speech_requests and now-self.speech_requests[0][0]>60:self.speech_requests.popleft()
                    if len(self.speech_requests)>=24 or sum(v for _,v in self.speech_requests)+len(text)>10000:
                        return reply(429,{"detail":"Voice usage limit reached. Wait one minute or use device voice."})
                    self.speech_requests.append((now,len(text)))
                try:
                    audio=(gemini_speech(text,body.get("locale"),body.get("gender","female"),float(body.get("rate",.9)),key,gemini_tts_model)
                           if provider=="gemini" else synthesize(provider,text,body.get("locale"),body.get("gender","female"),float(body.get("rate",.9)),key,azure_key,azure_region))
                except ValueError:raise
                except Exception as e:return reply(429 if is_rate_limit(e) else 502,{"detail":provider_error(e,provider) if provider=="gemini" else "Hosted audio is unavailable. Check provider credentials, quota, or device voice."})
                return reply(200,audio)
            if path=="/api/transcribe" and method=="POST":
                provider=body.get("provider","gemini" if gemini_key else "groq")
                if provider not in ("gemini","groq"):raise ValueError("Invalid voice provider.")
                key=str(body.get("api_key") or (gemini_key if provider=="gemini" else server_key)).strip()
                if not key or len(key)>500:raise ValueError("Configure the selected API key first.")
                if body.get("consent") is not True:raise ValueError("Microphone consent is required.")
                data=body.get("data")
                if not isinstance(data,str) or len(data)>8*1024*1024*4//3+8:raise ValueError("Recording exceeds 8 MB.")
                raw=base64.b64decode(data,validate=True)
                if not raw:raise ValueError("Recording is empty.")
                extension=body.get("extension","webm")
                if extension not in ("webm","ogg","wav","mp4"):raise ValueError("Unsupported audio format.")
                try:
                    if provider=="gemini":
                        return reply(200,{"text":gemini_transcribe(raw,extension,body.get("language","English"),key,gemini_transcribe_model)})
                    tr=Groq(api_key=key,timeout=60).audio.transcriptions.create(model="whisper-large-v3-turbo",file=("recording."+extension,raw),response_format="json")
                except Exception as e:return reply(429 if is_rate_limit(e) else 400,{"detail":provider_error(e,provider)})
                return reply(200,{"text":str(tr.text or "")[:4000]})
            match=re.fullmatch(r"/api/chats/([a-f0-9]{32})(?:/(generate|stop|progress/([a-f0-9]{32})))?",path)
            if not match:return reply(403,{"detail":"Operation unavailable."})
            cid,action,mid=match.groups()
            with self.lock:
                if cid not in self.chats:return reply(404,{"detail":"Conversation not found."})
                if action is None:
                    if method=="GET":return reply(200,copy.deepcopy(self.chats[cid]))
                    if cid in self.jobs:raise ValueError("Stop the current response first.")
                    if method=="PATCH":
                        if "title" not in body and "pinned" not in body:raise ValueError("No supported changes.")
                        if "title" in body:
                            title=str(body["title"]).strip()[:100]
                            if not title:raise ValueError("Enter a title.")
                            self.chats[cid]["title"]=title
                        if "pinned" in body:
                            if not isinstance(body["pinned"],bool):raise ValueError("Invalid pin value.")
                            self.chats[cid]["pinned"]=body["pinned"]
                        return reply(200,{"ok":True})
                    if method=="DELETE":del self.chats[cid];return reply(200,{"ok":True})
                if action=="stop" and method=="POST":
                    if cid in self.jobs:self.jobs[cid].set()
                    return reply(200,{"ok":True})
                if mid and method=="GET":
                    try:
                        current=copy.deepcopy(self._find(cid,mid))
                        if current.get("status")=="generating" and current.get("metrics") and current.get("started_at"):
                            metrics=current["metrics"]
                            elapsed=max(metrics["elapsed_ms"],round((time.time()-current["started_at"])*1000))
                            extra=elapsed-metrics["elapsed_ms"]
                            metrics["elapsed_ms"]=elapsed
                            if metrics.get("steps"):metrics["steps"][-1]["elapsed_ms"]+=extra
                        return reply(200,current)
                    except StopIteration:return reply(404,{"detail":"Message not found."})
            if action=="generate" and method=="POST":return reply(200,self.start(cid,body,server_key,default_model,gemini_key,gemini_model))
            return reply(403,{"detail":"Operation unavailable."})
        except (ValueError,KeyError,TypeError) as e:return reply(400,{"detail":str(e)[:250]})
        except Exception:return reply(500,{"detail":"Workspace request failed. Try again."})
