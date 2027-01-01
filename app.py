"""Premium native Streamlit component entry point — no companion HTTP server."""
import os
from pathlib import Path
import streamlit as st
from streamlit.components.v1 import declare_component
from workspace import Workspace
from gemini_core import DEFAULT_MODEL, DEFAULT_TTS, DEFAULT_TRANSCRIBE

ROOT=Path(__file__).resolve().parent
try:
    from dotenv import load_dotenv
    load_dotenv(ROOT/".env")
except ImportError: pass

st.set_page_config(page_title="Vakeel AI – Legal Workspace",page_icon="⚖️",layout="wide",initial_sidebar_state="collapsed")
st.markdown("""
<style>
[data-testid="stMainBlockContainer"],.block-container{max-width:100%!important;padding:0!important;}
[data-testid="stHeader"]{height:0!important;background:transparent!important;}
[data-testid="stAppDeployButton"]{display:none;}
[data-testid="stVerticalBlock"]{gap:0!important;}
iframe[title*="vakeel_workspace"]{width:100%!important;border:0!important;}
</style>
""",unsafe_allow_html=True)

def secret(name,default=""):
    if os.getenv(name):return os.getenv(name)
    try:return str(st.secrets.get(name,default))
    except Exception:return default

if "workspace" not in st.session_state:st.session_state.workspace=Workspace()
if "reply" not in st.session_state:st.session_state.reply=None
if "last_id" not in st.session_state:st.session_state.last_id=None

component=declare_component("vakeel_workspace",path=str(ROOT/"cloud_ui"))
event=component(reply=st.session_state.reply,key="vakeel_premium",default=None)
if isinstance(event,dict) and isinstance(event.get("id"),str) and event["id"]!=st.session_state.last_id:
    st.session_state.last_id=event["id"]
    st.session_state.reply=st.session_state.workspace.dispatch(event,secret("GROQ_API_KEY"),secret("GROQ_MODEL","openai/gpt-oss-120b"),secret("AZURE_SPEECH_KEY"),secret("AZURE_SPEECH_REGION"),gemini_key=secret("GEMINI_API_KEY"),gemini_model=secret("GEMINI_MODEL",DEFAULT_MODEL),gemini_tts_model=secret("GEMINI_TTS_MODEL",DEFAULT_TTS),gemini_transcribe_model=secret("GEMINI_TRANSCRIBE_MODEL",DEFAULT_TRANSCRIBE))
    st.rerun()
