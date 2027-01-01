"""Run Vakeel AI in a top-level browser document at http://127.0.0.1:8501.

Loopback only. The shared workspace logic remains the source of truth.
Streamlit's app.py remains available for cloud deployments.
"""
from __future__ import annotations
import argparse
import json
import mimetypes
import os
import re
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit,unquote
from dotenv import load_dotenv
from workspace import Workspace
from gemini_core import DEFAULT_MODEL,DEFAULT_TTS,DEFAULT_TRANSCRIBE
from mac_voice import available,synthesize_local

ROOT=Path(__file__).resolve().parent
UI=ROOT/"cloud_ui"
MAX_BODY=12*1024*1024
load_dotenv(ROOT/".env")

class LocalServer(ThreadingHTTPServer):
    daemon_threads=True
    def __init__(self,port=8501,workspace=None):
        self.workspace=workspace or Workspace()
        super().__init__(("127.0.0.1",port),LocalHandler)

class LocalHandler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass  # no prompts, keys or voice payloads in access logs
    def _host_ok(self):
        port=self.server.server_port
        return self.headers.get("Host","") in (f"127.0.0.1:{port}",f"localhost:{port}")
    def _send(self,status,data,mime):
        self.send_response(status)
        self.send_header("Content-Type",mime)
        self.send_header("Content-Length",str(len(data)))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("X-Frame-Options","DENY")
        self.send_header("Permissions-Policy","microphone=(self), camera=(), geolocation=()")
        self.send_header("Referrer-Policy","no-referrer")
        self.end_headers()
        self.wfile.write(data)
    def _json(self,status,value):
        self._send(status,json.dumps(value,ensure_ascii=False).encode(),"application/json; charset=utf-8")
    def do_GET(self):
        if not self._host_ok():return self._json(403,{"detail":"Only this local application may be accessed."})
        url=unquote(urlsplit(self.path).path)
        name="index.html" if url=="/" else url.lstrip("/")
        path=(UI/name).resolve()
        if not path.is_relative_to(UI.resolve()) or not path.is_file() or path.suffix not in (".html",".js",".css",".png",".svg",".woff2"):
            return self._json(404,{"detail":"Not found."})
        return self._send(200,path.read_bytes(),mimetypes.guess_type(path.name)[0] or "application/octet-stream")
    def do_POST(self):
        # Require same-origin JSON requests with a non-simple custom header;
        # no CORS/preflight support. Reject DNS rebinding via Host.
        origin=self.headers.get("Origin","")
        expected="http://"+self.headers.get("Host","")
        if (not self._host_ok() or origin not in ("",expected) or self.headers.get("X-Vakeel-Local")!="1"):
            return self._json(403,{"detail":"Cross-origin access denied."})
        if self.path!="/rpc":return self._json(404,{"detail":"Not found."})
        if self.headers.get_content_type()!="application/json" or self.headers.get("Transfer-Encoding"):
            return self._json(415,{"detail":"JSON required."})
        try:
            size=int(self.headers.get("Content-Length","0"))
            if not 0<size<=MAX_BODY: return self._json(413,{"detail":"Request exceeds the local size limit."})
            self.connection.settimeout(15)
            event=json.loads(self.rfile.read(size))
            if not isinstance(event,dict):raise ValueError()
        except (ValueError,OSError):return self._json(400,{"detail":"Invalid request."})
        rid=event.get("id")
        body=event.get("body")
        if not isinstance(rid,str) or not re.fullmatch(r"[a-f0-9]{32}",rid):return self._json(400,{"detail":"Invalid request ID."})
        if event.get("path")=="/api/speech" and event.get("method")=="POST" and isinstance(body,dict) and body.get("provider")=="mac":
            # Local text never passes to hosted TTS; use explicit user playback intent.
            try:
                if body.get("consent") is not True:raise ValueError("Speech permission required.")
                audio=synthesize_local(body.get("text"),body.get("locale"),body.get("gender","female"),float(body.get("rate",.9)))
                return self._json(200,{"id":rid,"status":200,"body":audio})
            except (ValueError,TypeError) as e:
                return self._json(200,{"id":rid,"status":400,"body":{"detail":str(e)[:200]}})
        get=os.getenv
        reply=self.server.workspace.dispatch(event,get("GROQ_API_KEY",""),get("GROQ_MODEL","openai/gpt-oss-120b"),
            get("AZURE_SPEECH_KEY",""),get("AZURE_SPEECH_REGION",""),gemini_key=get("GEMINI_API_KEY",""),
            gemini_model=get("GEMINI_MODEL",DEFAULT_MODEL),gemini_tts_model=get("GEMINI_TTS_MODEL",DEFAULT_TTS),
            gemini_transcribe_model=get("GEMINI_TRANSCRIBE_MODEL",DEFAULT_TRANSCRIBE))
        if str(event.get("path","")).split("?")[0]=="/api/state" and reply.get("status")==200:
            reply["body"]["local_voice"]=available()
            reply["body"]["standalone"]=True
        return self._json(200,reply)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port",type=int,default=8501)
    args=parser.parse_args()
    try:server=LocalServer(args.port)
    except OSError:
        parser.exit(1,"Port is busy. Stop Streamlit with Ctrl+C or choose --port 8502.\n")
    print(f"Vakeel AI local voice mode: http://127.0.0.1:{server.server_port}",flush=True)
    print("Use Chrome or Zen. Allow microphone access and Test voice in Settings. Ctrl+C to stop.",flush=True)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
if __name__=="__main__":main()
