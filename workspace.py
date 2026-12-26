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
from collections import deque
from speech_core import synthesize
from rag_core import BM25Index, SemanticIndex, load_public, parse_pdf, retrieve, merge_results, make_messages, citations, topic_context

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

def provider_error(e):
    status=getattr(e,"status_code",None)
    if status==401:return "Groq rejected the API key. Check Settings."
    if status==429:return "Provider rate limit reached. Wait and try again."
    if status==404:return "The selected model is unavailable. Choose a valid model."
    if status in (400,422):return "Provider rejected the request. Check the model and input."
    return "Request failed ("+type(e).__name__+"). Check your connection and settings."

class Workspace:
    def __init__(self):
        self.lock=threading.RLock()
        self.chats={}
        self.jobs={}
        self.private=None
        self.private_count=0
        self.owner=None
        self.speech_requests=deque()

    def knowledge(self,mode="fast"):
        with self.lock:
            return {"ready":True,"documents":34 if self.private is None else self.private_count,
                    "chunks":15982 if self.private is None else len(self.private.passages),
                    "engine":"BM25 + statute matching" if mode=="fast" else "Hybrid · optional FAISS",
                    "dataset":"Indian legal references" if self.private is None else "Uploaded PDFs (private session)",
                    "private":self.private is not None}

    def list_chats(self):
        with self.lock:
            return [{"id":k,"title":v["title"]} for k,v in sorted(self.chats.items(),key=lambda item:item[1]["updated"],reverse=True)]

    def _generation(self,cid,mid,question,prior,settings,key,private_index,stop):
        passages=[]
        notices=[]
        try:
            mode=settings.get("mode","fast")
            language=settings.get("language","English")
            if language not in ("English","Telugu","Hindi","English + Telugu"):language="English"
            source_mode=settings.get("source_mode","official")
            engine="BM25 + statute matching"
            sem=None
            if mode=="hybrid":
                try:sem=optional_semantic();engine="FAISS + BM25"
                except Exception:notices.append("Semantic model unavailable; used BM25 for retrieval.")
            k=min(10,max(3,int(settings.get("top_k",6))))
            pub=[];priv=[]
            if source_mode in ("official","both"):
                pub=retrieve(public_index(),question,prior,sem,k=k)
            if source_mode in ("private","both") and private_index:
                psem=None
                if sem:
                    try:psem=SemanticIndex(private_index.passages,sem.model)
                    except Exception:notices.append("Used keyword search for uploaded PDFs.")
                priv=retrieve(private_index,question,prior,psem,k=k)
            passages=merge_results(pub,priv,k=k)
            allow_general=bool(settings.get("allow_general",True))
            if stop.is_set():return
            if not passages and not allow_general:
                text={"English":"No supporting material was found. Try a more specific legal question or upload a relevant PDF.","Telugu":"సంబంధిత ఆధార పత్రం కనుగొనబడలేదు. మరింత నిర్దిష్టమైన ప్రశ్న అడగండి.","Hindi":"संबंधित स्रोत नहीं मिला। अधिक विशिष्ट प्रश्न पूछें।"}.get(language,"No supporting material was found.")
                with self.lock:self._find(cid,mid)["content"]=text
                return
            client=Groq(api_key=key,timeout=90,max_retries=1)
            stream=client.chat.completions.create(model=settings["model"],messages=make_messages(question,passages,language,settings.get("style","Simple explanation"),prior if prior else "",allow_general,voice_mode=settings.get("voice_mode") is True),
                temperature=.2,stream=True)
            try:
                for event in stream:
                    if stop.is_set():break
                    if event.choices:
                        token=event.choices[0].delta.content
                        if token:
                            with self.lock:self._find(cid,mid)["content"]+=token
            finally:
                close=getattr(stream,"close",None)
                if close:close()
            with self.lock:
                m=self._find(cid,mid)
                m["content"]=re.sub(r"\[S(\d+)\]",lambda match:match.group(0) if 1<=int(match.group(1))<=len(passages) else "",m["content"])
                if not m["content"].strip() and not stop.is_set():raise RuntimeError("Empty response")
                refs=citations(m["content"],passages)
                m["sources"]=[{"id":r["id"],"name":r["title"],"page":r["page"],"heading":r["jurisdiction"],"source":"Private upload" if r["private"] else "Public source snapshot","text":r["text"],"url":r["url"]} for r in refs]
                m["answer_mode"]="source_linked" if refs else ("general" if allow_general else "strict")
                m["engine"]=engine
                if notices:m["notice"]=" ".join(notices)
        except Exception as e:
            with self.lock:
                m=self._find(cid,mid);m["error"]=provider_error(e);m["status"]="error"
        finally:
            with self.lock:
                m=self._find(cid,mid)
                if m["status"]=="generating":m["status"]="stopped" if stop.is_set() else "done"
                self.jobs.pop(cid,None)
                self.chats[cid]["updated"]=time.time()

    def _find(self,cid,mid):
        return next(m for m in self.chats[cid]["messages"] if m["id"]==mid)

    def start(self,cid,body,server_key,default_model):
        key=str(body.get("api_key") or server_key).strip()
        if not key:raise ValueError("Add your Groq API key in Settings.")
        if len(key)>500:raise ValueError("Invalid API key.")
        model=str(body.get("model") or default_model).strip()[:200]
        if not model:raise ValueError("Select a model.")
        source_mode=body.get("source_mode","official")
        if source_mode not in ("official","private","both"):raise ValueError("Invalid knowledge source.")
        if source_mode!="official" and (not body.get("private_consent") or self.private is None):
            raise ValueError("Upload documents and allow relevant text to be sent to Groq, or select official sources.")
        with self.lock:
            if cid in self.jobs:raise ValueError("Stop the current response first.")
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
                del messages[target:]
            if not q or len(q)>4000:raise ValueError("Enter a question under 4,000 characters.")
            prior=topic_context(messages,q)
            messages.append(message("user",q))
            m=message("assistant",status="generating");messages.append(m)
            if chat["title"]=="New conversation":chat["title"]=q[:80]
            chat["updated"]=time.time()
            settings={k:v for k,v in body.items() if k!="api_key"};settings["model"]=model
            stop=threading.Event();self.jobs[cid]=stop
            thread=threading.Thread(target=self._generation,args=(cid,m["id"],q,prior,settings,key,self.private,stop),daemon=True)
            thread.start()
            return {"id":m["id"]}

    def dispatch(self,event,server_key="",default_model="openai/gpt-oss-120b",azure_key="",azure_region=""):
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
                return reply(200,{"chats":self.list_chats(),"server_key":bool(server_key),"azure_voice":bool(azure_key and azure_region),"default_model":default_model,"knowledge":self.knowledge(parse_qs(parts.query).get("mode",["fast"])[0])})
            if path=="/api/chats" and method=="POST":
                with self.lock:
                    cid=uuid.uuid4().hex;self.chats[cid]={"id":cid,"title":"New conversation","messages":[],"updated":time.time()}
                return reply(200,{"id":cid})
            if path=="/api/chats" and method=="GET":return reply(200,self.list_chats())
            if path=="/api/library" and method=="POST":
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
                with self.lock:self.private=BM25Index(docs);self.private_count=len(files)
                return reply(200,self.knowledge())
            if path=="/api/library/reset" and method=="POST":
                with self.lock:self.private=None;self.private_count=0
                return reply(200,self.knowledge())
            if path=="/api/speech" and method=="POST":
                if body.get("consent") is not True:raise ValueError("Hosted speech consent is required.")
                provider=body.get("provider")
                text=body.get("text")
                if provider not in ("groq","azure") or not isinstance(text,str) or not text.strip() or len(text)>1000:
                    raise ValueError("Invalid speech request.")
                key=str(body.get("api_key") or server_key).strip()
                if len(key)>500:raise ValueError("Invalid API key.")
                with self.lock:
                    now=time.monotonic()
                    while self.speech_requests and now-self.speech_requests[0][0]>60:self.speech_requests.popleft()
                    if len(self.speech_requests)>=24 or sum(v for _,v in self.speech_requests)+len(text)>10000:
                        return reply(429,{"detail":"Voice usage limit reached. Wait one minute or use device voice."})
                    self.speech_requests.append((now,len(text)))
                try:
                    audio=synthesize(provider,text,body.get("locale"),body.get("gender","female"),
                                     float(body.get("rate",.9)),key,azure_key,azure_region)
                except ValueError:raise
                except Exception:return reply(502,{"detail":"Hosted audio is unavailable. Check provider credentials, quota, or device voice."})
                return reply(200,audio)
            if path=="/api/transcribe" and method=="POST":
                key=str(body.get("api_key") or server_key).strip()
                if not key:raise ValueError("Add a Groq API key first.")
                if body.get("consent") is not True:raise ValueError("Microphone consent is required.")
                data=body.get("data")
                if not isinstance(data,str) or len(data)>8*1024*1024*4//3+8:raise ValueError("Recording exceeds 8 MB.")
                raw=base64.b64decode(data,validate=True)
                if not raw:raise ValueError("Recording is empty.")
                extension=body.get("extension","webm")
                if extension not in ("webm","ogg","wav","mp4"):raise ValueError("Unsupported audio format.")
                try:
                    tr=Groq(api_key=key,timeout=60).audio.transcriptions.create(model="whisper-large-v3-turbo",file=("recording."+extension,raw),response_format="json")
                except Exception as e:return reply(400,{"detail":provider_error(e)})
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
                        title=str(body.get("title","")).strip()[:100]
                        if not title:raise ValueError("Enter a title.")
                        self.chats[cid]["title"]=title;return reply(200,{"ok":True})
                    if method=="DELETE":del self.chats[cid];return reply(200,{"ok":True})
                if action=="stop" and method=="POST":
                    if cid in self.jobs:self.jobs[cid].set()
                    return reply(200,{"ok":True})
                if mid and method=="GET":
                    try:return reply(200,copy.deepcopy(self._find(cid,mid)))
                    except StopIteration:return reply(404,{"detail":"Message not found."})
            if action=="generate" and method=="POST":return reply(200,self.start(cid,body,server_key,default_model))
            return reply(403,{"detail":"Operation unavailable."})
        except (ValueError,KeyError,TypeError) as e:return reply(400,{"detail":str(e)[:250]})
        except Exception:return reply(500,{"detail":"Workspace request failed. Try again."})
