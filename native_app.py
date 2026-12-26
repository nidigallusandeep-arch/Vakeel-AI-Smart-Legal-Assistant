"""Vakeel AI — native Streamlit workspace. Run: streamlit run app.py"""
import hashlib
import json
import os
import pathlib
import time
import uuid
import re

import streamlit as st
import streamlit.components.v1 as components
from groq import Groq
from rag_core import (BM25Index, SemanticIndex, load_public, parse_pdf,
                      retrieve, merge_results, make_messages, citations)

try:
    from dotenv import load_dotenv
    load_dotenv(pathlib.Path(__file__).resolve().parent / ".env")
except ImportError:
    pass

ROOT=pathlib.Path(__file__).resolve().parent
CORPUS=ROOT/"data"/"Vakeel_AI_Lightweight_RAG_Dataset.zip"
st.set_page_config(page_title="Vakeel AI | Legal workspace",page_icon="⚖️",layout="wide",initial_sidebar_state="expanded")

st.markdown("""
<style>
:root {--ink:#eaf1ef; --muted:#a7bcb9; --gold:#d9b77b; --panel:#1b3038; --border:#38515a;}
[data-testid="stAppViewContainer"] {background: radial-gradient(ellipse at 75% 0%, #203b42 0%, #111f25 48%, #111f25 100%);}
[data-testid="stSidebar"] {background:#16282e;border-right:1px solid #355059;}
[data-testid="stHeader"] {background:transparent;}
.block-container {max-width:1050px;padding-top:2.3rem;padding-bottom:5.5rem;}
[data-testid="stSidebar"] .block-container {padding-top:2rem;}
.brand {display:flex;align-items:center;gap:12px;margin-bottom:1.2rem}
.brandmark {width:43px;height:43px;border-radius:13px;background:#c8a66c;color:#14262c;display:grid;place-items:center;font-size:24px}
.brandname {font-size:1.42rem;font-weight:760;letter-spacing:-.04em;color:#f2eee6}
.brandsub {font-size:.78rem;color:#a4b9b4;margin-top:2px}
.workspace {display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #344b51;padding-bottom:14px;margin-bottom:20px}
.workspace strong {font-size:.94rem;color:#f1efea;letter-spacing:.015em}
.workspace span {color:#c9ad7a;font-size:.79rem;}
.hero {padding:2.25rem 0 1.6rem;animation:rise .45s ease-out;}
.hero .eyebrow {color:#d9b77b;font-weight:600;letter-spacing:.04em;font-size:.86rem;}
.hero h1 {font-family:Georgia,serif;font-weight:400;font-size:clamp(2rem,4.8vw,3.65rem);line-height:1.12;letter-spacing:-.05em;color:#f5f0e4;margin:.5rem 0 .65rem;}
.hero p {font-size:1rem;max-width:650px;color:#b6cac4;line-height:1.6;}
[data-testid="stChatMessage"] {border:1px solid #334a52;border-radius:16px;padding:1rem;background:rgba(21,41,47,.82);}
[data-testid="stChatMessage"] p {line-height:1.65;}
.stButton>button,.stDownloadButton>button {border-radius:10px;border:1px solid #486068;transition:background .15s, border-color .15s;}
.stButton>button:hover {border-color:#d9b77b;background:#283e44;}
.stButton>button[kind="primary"] {background:#c9a76a;color:#122329;border-color:#c9a76a;font-weight:670;}
.st-key-topics [data-testid="stButton"] button {height:76px;text-align:left;justify-content:flex-start;background:#1c3239;line-height:1.45;}
[data-testid="stChatInput"] {border-radius:16px;}
@keyframes rise {from{opacity:.15;transform:translateY(7px)}to{opacity:1;transform:none}}
@media(max-width:640px){.block-container{padding-top:1.4rem}.hero{padding-top:1rem}.workspace span{font-size:.7rem}}
@media(prefers-reduced-motion:reduce){.hero{animation:none}}
</style>
""",unsafe_allow_html=True)

def setting(name,default=""):
    if os.getenv(name):return os.getenv(name)
    try:return st.secrets.get(name,default)
    except (FileNotFoundError,NotADirectoryError):return default
    except Exception:return default

def new_chat():
    key=uuid.uuid4().hex
    st.session_state.chats[key]={"title":"New conversation","messages":[],"created":time.time()}
    st.session_state.active=key
    return key

def init():
    for k,v in {"chats":{},"active":None,"upload_cache":{},"seen_audio":set(),"pending":None,"voice_notice":None,"upload_generation":{}}.items():
        if k not in st.session_state:st.session_state[k]=v
    if not st.session_state.active or st.session_state.active not in st.session_state.chats:new_chat()
init()

@st.cache_resource(show_spinner="Preparing searchable legal references…")
def public_index():
    return BM25Index(load_public(CORPUS))

@st.cache_resource(show_spinner="Loading multilingual embedding model and indexing public references…")
def semantic_public():
    return SemanticIndex(public_index().passages)

def safe_err(e):
    # Avoid showing keys, URLs with credentials or raw provider payloads.
    status=getattr(e,"status_code",None)
    if status==401:return "Groq rejected the API key. Check Settings."
    if status==429:return "Groq rate limit reached. Wait briefly and retry."
    if status==404:return "The model or endpoint was not found. Choose an available chat model."
    if status in (400,422):return "Groq rejected the request. Check the selected model and input."
    return f"Request failed ({type(e).__name__}). Check connection and settings, then retry."

with st.sidebar:
    st.markdown('<div class="brand"><div class="brandmark">⚖</div><div><div class="brandname">Vakeel AI</div><div class="brandsub">Legal workspace</div></div></div>',unsafe_allow_html=True)
    if st.button("＋  New conversation",type="primary",use_container_width=True):
        new_chat();st.rerun()
    search=st.text_input("Search conversations",placeholder="Search titles",label_visibility="collapsed")
    st.caption("CONVERSATIONS")
    for chat_id,chat in sorted(st.session_state.chats.items(),key=lambda x:x[1]["created"],reverse=True):
        if search.casefold() not in chat["title"].casefold():continue
        if st.button(chat["title"][:55],key="chat_"+chat_id,use_container_width=True,type="primary" if chat_id==st.session_state.active else "secondary"):
            st.session_state.active=chat_id;st.rerun()
    active=st.session_state.chats[st.session_state.active]
    with st.expander("Manage conversation"):
        title=st.text_input("Conversation title",value=active["title"],key="title_"+st.session_state.active,max_chars=80)
        if st.button("Rename",use_container_width=True):
            if title.strip():active["title"]=title.strip();st.rerun()
        export=json.dumps({"title":active["title"],"messages":active["messages"]},ensure_ascii=False,indent=2)
        st.download_button("Export conversation",export,"vakeel_chat.json",mime="application/json",use_container_width=True)
        if st.button("Delete conversation",use_container_width=True):
            cid=st.session_state.active;del st.session_state.chats[cid]
            st.session_state.upload_cache.pop(cid,None)
            st.session_state.active=next(iter(st.session_state.chats),None)
            st.rerun()
    st.divider()
    language=st.selectbox("Response language",["English","Telugu","Hindi"],key="language")
    style=st.selectbox("Response style",["Simple explanation","Detailed explanation","Interview / learning","Document summary"],key="style")
    with st.expander("AI settings",expanded=not bool(setting("GROQ_API_KEY"))):
        key_input=st.text_input("Groq API key",type="password",help="Optional if configured in Streamlit secrets or .env.")
        api_key=key_input.strip() or str(setting("GROQ_API_KEY","")).strip()
        if api_key:st.success("API key configured")
        else:st.warning("Add your Groq API key to generate answers.")
        model=st.text_input("Groq chat model",value=str(setting("GROQ_MODEL","openai/gpt-oss-120b")))
        if st.button("Check API and models",use_container_width=True,disabled=not api_key):
            try:
                available=[m.id for m in Groq(api_key=api_key,timeout=30).models.list().data]
                st.success("Connection successful")
                st.write(available)
            except Exception as e:st.error(safe_err(e))
        allow_general=st.checkbox("Answer beyond the knowledge base",value=True,help="General explanations are labeled separately. Unsupported legal specifics are not provided.")
        semantic_on=st.checkbox("Multilingual semantic + BM25",value=False,help="Requires optional requirements-semantic.txt; initial indexing may take time and RAM.")
        st.caption("Default: fast BM25 with statute-name and abbreviation expansion. Telugu cross-language retrieval improves with multilingual embeddings.")
    with st.expander("Knowledge base"):
        mode=st.radio("Search in",["Official references","My uploaded PDFs","Both"],key="retrieval_mode")
        st.caption("34 public source PDFs · 4,239 extracted page records. Not a current-law certification.")
        incoming=st.file_uploader("Add text-based legal PDFs",type=["pdf"],accept_multiple_files=True,key="pdf_"+st.session_state.active+"_"+str(st.session_state.upload_generation.get(st.session_state.active,0)))
        if incoming:st.warning("Uploads are private to this browser session's conversation. Retrieved excerpts are sent to Groq only with your permission. Avoid confidential personal data.")
        private_consent=st.checkbox("Allow relevant uploaded excerpts to be sent to Groq",key="consent_"+st.session_state.active)
        if st.button("Remove processed PDFs",use_container_width=True,key="clear_"+st.session_state.active):
            st.session_state.upload_cache.pop(st.session_state.active,None)
            st.session_state.upload_generation[st.session_state.active]=st.session_state.upload_generation.get(st.session_state.active,0)+1
            st.rerun()
    with st.expander("Voice conversation"):
        voice_on=st.checkbox("Enable microphone")
        voice_consent=st.checkbox("Allow audio to be sent to Groq for transcription",disabled=not voice_on)
        read_auto=st.checkbox("Try spoken reply after voice question",value=True,disabled=not voice_on)
        recording=st.audio_input("Record question, then stop to send",disabled=not(voice_on and voice_consent and api_key),key="record_"+st.session_state.active) if voice_on else None
        st.caption("Voice capture sends after recording stops. Browser read-aloud depends on installed voices and autoplay permission.")
    st.caption("Educational legal information • verify with official sources")

chat=st.session_state.chats[st.session_state.active]
messages=chat["messages"]

def get_private():
    if mode=="Official references":return None
    if not private_consent:raise ValueError("Enable consent for uploaded excerpts or search official references only.")
    if not incoming:
        st.session_state.upload_cache.pop(st.session_state.active,None)
        return None
    if len(incoming)>4:raise ValueError("Upload at most four PDFs.")
    digest=tuple(sorted(hashlib.sha256(x.getvalue()).hexdigest() for x in incoming))
    cache=st.session_state.upload_cache.get(st.session_state.active)
    if cache and cache[0]==digest:return cache[1]
    passages=[]
    for f in incoming:passages.extend(parse_pdf(f.name,f.getvalue()))
    if not passages:return None
    idx=BM25Index(passages)
    st.session_state.upload_cache[st.session_state.active]=(digest,idx)
    return idx

def speak_widget(text, lang, autoplay=False):
    # Only plain answer text crosses into this static read-aloud component; no API key.
    # Encoding escapes script terminators and other HTML-significant characters.
    plain=re.sub(r"\[S\d+\]","",text)
    plain=re.sub(r"[*#\x60]","",plain)
    plain=re.sub(r"https?://\S+","",plain)[:12000]
    data=json.dumps({"text":plain,"lang":{"English":"en-IN","Telugu":"te-IN","Hindi":"hi-IN"}.get(lang,"en-IN"),"auto":bool(autoplay)},ensure_ascii=True).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    render_iframe = st.iframe if hasattr(st,"iframe") else components.html
    render_iframe("""
    <div style="font:13px system-ui;color:#bdd0cc;display:flex;gap:8px;align-items:center">
      <button id="play" style="background:#263c43;color:#e9eee9;border:1px solid #52686f;border-radius:8px;padding:7px 12px;cursor:pointer">▶ Read aloud</button>
      <button id="stop" style="background:#263c43;color:#e9eee9;border:1px solid #52686f;border-radius:8px;padding:7px 12px;cursor:pointer">■ Stop audio</button>
      <span id="status"></span>
    </div><script>
    const data="""+data+""";
    const status=document.getElementById("status");
    const synth=window.speechSynthesis;
    let current=null;
    function play(){
      if(!synth || !window.SpeechSynthesisUtterance){status.textContent="Speech unavailable in this browser.";return;}
      synth.cancel();
      current=new SpeechSynthesisUtterance(data.text);current.lang=data.lang;
      const voice=synth.getVoices().find(v=>v.lang.toLowerCase()===data.lang.toLowerCase())||synth.getVoices().find(v=>v.lang.toLowerCase().split("-")[0]===data.lang.split("-")[0]);
      if(voice)current.voice=voice;else status.textContent="Matching language voice may not be installed.";
      current.onstart=()=>status.textContent="Speaking…";
      current.onend=()=>status.textContent="";
      current.onerror=()=>status.textContent="Playback unavailable. Check voice and browser settings.";
      synth.speak(current);
    }
    document.getElementById("play").onclick=play;
    document.getElementById("stop").onclick=()=>{if(synth)synth.cancel();status.textContent="Stopped.";};
    if(data.auto){try{play();}catch(e){status.textContent="Press Read aloud to listen.";}}
    </script>""",height=46)

def display_assistant(m,fresh=False):
    st.markdown(m["content"])
    if m.get("sources"):
        with st.expander(f"Source citations · {len(m['sources'])}"):
            for s in m["sources"]:
                st.write(f"{s['id']} · {s['title']} — PDF page {s['page']}")
                if s.get("url","").startswith("https://"):st.markdown("[Open reference PDF](<"+s["url"]+">)")
                if s.get("private"):st.caption("Private user-provided document")
                st.text(s["text"][:1400])
    elif not m.get("error"):
        if m.get("answer_mode")=="general":
            labels={"English":"General explanation · No supporting knowledge-base citation; verify important details.","Telugu":"సాధారణ వివరణ · ఆధార పత్రం లేదు; ముఖ్యమైన వివరాలను ధృవీకరించండి.","Hindi":"सामान्य जानकारी · ज्ञान-आधार का संदर्भ नहीं है; महत्वपूर्ण विवरण सत्यापित करें।"}
            st.info(labels.get(m.get("language"),labels["English"]))
        else:st.caption("No supporting source citation returned.")
    if m.get("content") and not m.get("error"):
        if fresh and m.get("voice") and read_auto:speak_widget(m["content"],m.get("language",language),True)
        else:
            with st.expander("Listen / read aloud"):
                speak_widget(m["content"],m.get("language",language))

st.markdown('<div class="workspace"><strong>Legal information assistant</strong><span>INDIAN LAW &nbsp;·&nbsp; RAG</span></div>',unsafe_allow_html=True)
pending=None
if not messages:
    st.markdown('<div class="hero"><div class="eyebrow">LAW, MADE UNDERSTANDABLE</div><h1>Clarity for your<br>legal questions.</h1><p>Explore Indian laws, understand legal terminology, and ask questions about documents with source-grounded explanations.</p></div>',unsafe_allow_html=True)
    topics=[("Constitution & rights","Explain fundamental rights in India"),("Consumer protection","What is the Consumer Protection Act?"),("Criminal law","What is the Bharatiya Nyaya Sanhita?"),("Family & marriage","Explain the Hindu Marriage Act"),("Employment & wages","What is the Code on Wages?"),("Legal aid & RTI","What is the right to information?")]
    with st.container(key="topics"):
        for j in range(0,len(topics),2):
            cols=st.columns(2)
            for col,(label,q) in zip(cols,topics[j:j+2]):
                with col:
                    if st.button(label+"  ↗",key="topic_"+label,use_container_width=True):pending=q
else:
    for i,m in enumerate(messages):
        with st.chat_message(m["role"],avatar="⚖️" if m["role"]=="assistant" else None):
            if m["role"]=="assistant":display_assistant(m)
            else:st.markdown(m["content"])
    if messages[-1]["role"]=="assistant":
        if st.button("↻ Regenerate last answer",key="regenerate"):
            if len(messages)>=2 and messages[-2]["role"]=="user":
                pending=messages[-2]["content"];messages.pop();messages.pop()
                st.session_state.pending=pending;st.rerun()

st.caption("Legal information only, not a substitute for an advocate. For case-specific decisions, verify current law.")
typed=st.chat_input("Ask a legal question…",max_chars=4000)
question=typed or pending or st.session_state.pending
st.session_state.pending=None
from_voice=False
if recording is not None and voice_on and voice_consent and api_key:
    raw=recording.getvalue();fingerprint=hashlib.sha256(raw).hexdigest()
    if fingerprint not in st.session_state.seen_audio:
        st.session_state.seen_audio.add(fingerprint)
        try:
            if len(raw)>15*1024*1024:raise ValueError("Recording too large.")
            with st.spinner("Transcribing your recording…"):
                tr=Groq(api_key=api_key,timeout=60).audio.transcriptions.create(
                    model="whisper-large-v3-turbo",file=("recording.wav",raw),response_format="json")
                transcript=(tr.text or "").strip()
            if transcript:
                question=transcript[:4000];from_voice=True
            else:st.warning("No speech detected. Try recording again.")
        except Exception as e:st.error(safe_err(e))
if question:
    question=question.strip()
    if not api_key:
        st.warning("Add a Groq API key in AI settings, then send your question again.")
    elif question:
        prior=next((m["content"] for m in reversed(messages) if m["role"]=="user"),"")
        messages.append({"role":"user","content":question})
        if chat["title"]=="New conversation":chat["title"]=question[:65]
        with st.chat_message("user"):st.markdown(question)
        with st.chat_message("assistant",avatar="⚖️"):
            response_text="";source_rows=[];error=False;answer_mode="strict"
            placeholder=st.empty()
            try:
                with st.spinner("Retrieving relevant legal excerpts…"):
                    public=[];private=[]
                    if mode!="My uploaded PDFs":
                        ix=public_index()
                        sem=None
                        if semantic_on:
                            try:sem=semantic_public()
                            except ImportError:st.warning("Semantic dependencies not installed; using fast BM25 for this question.")
                        public=retrieve(ix,question,prior,sem)
                    if mode!="Official references":
                        pix=get_private()
                        if pix:
                            # Private semantic index is constructed locally, never shared across sessions.
                            sem=None
                            if semantic_on:
                                try:sem=SemanticIndex(pix.passages,semantic_public().model)
                                except ImportError:st.warning("Semantic dependencies not installed; using BM25 for uploaded PDFs.")
                            private=retrieve(pix,question,prior,sem)
                    passages=merge_results(public,private)
                if not passages and not allow_general:
                    response_text={"English":"I could not find supporting material in the selected knowledge base. Try a more specific question or upload a relevant PDF.","Telugu":"ఎంచుకున్న జ్ఞాన ఆధారంలో సంబంధిత సమాచారం దొరకలేదు. మరింత నిర్దిష్టమైన ప్రశ్న అడగండి లేదా సంబంధిత PDFని అప్‌లోడ్ చేయండి.","Hindi":"चुने गए ज्ञान-आधार में संबंधित जानकारी नहीं मिली। अधिक विशिष्ट प्रश्न पूछें या संबंधित PDF अपलोड करें।"}[language]
                    placeholder.markdown(response_text)
                else:
                    stream=Groq(api_key=api_key,timeout=90,max_retries=1).chat.completions.create(
                        model=model.strip(),messages=make_messages(question,passages,language,style,prior,allow_general),
                        temperature=.2,stream=True)
                    last=0.0
                    for event in stream:
                        if event.choices:
                            token=event.choices[0].delta.content
                            if token:
                                response_text+=token
                                if time.monotonic()-last>.09:placeholder.markdown(response_text+" ▌");last=time.monotonic()
                    if not response_text.strip():raise RuntimeError("Empty model response")
                    # Drop citation IDs outside the actual retrieved set, then classify answer provenance.
                    response_text=re.sub(r"\[S(\d+)\]",lambda m: m.group(0) if 1<=int(m.group(1))<=len(passages) else "",response_text)
                    placeholder.markdown(response_text)
                    source_rows=citations(response_text,passages)
                    answer_mode="source_linked" if source_rows else ("general" if allow_general else "strict")
            except (ValueError,FileNotFoundError,ImportError) as e:
                error=True
                response_text=(response_text+"\n\n" if response_text else "")+("Optional semantic dependencies are missing. Install requirements-semantic.txt or disable semantic search." if isinstance(e,ImportError) else str(e))
                placeholder.markdown(response_text)
            except Exception as e:
                error=True;response_text=(response_text+"\n\n" if response_text else "")+safe_err(e);placeholder.markdown(response_text)
            record={"role":"assistant","content":response_text,"sources":source_rows,"error":error,"language":language,"voice":from_voice,"answer_mode":answer_mode}
            messages.append(record)
            placeholder.empty()
            display_assistant(record,fresh=True)
