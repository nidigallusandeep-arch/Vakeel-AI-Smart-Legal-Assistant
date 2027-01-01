"""No external calls. Exercise the documented Gemini Interactions REST contract."""
import base64
import io
import json
import time
import unittest
import uuid
import wave
from unittest.mock import patch
import httpx
from gemini_core import GeminiClient, GeminiProviderError, synthesize, transcribe
from workspace import Workspace, provider_error
from api_budget import retry_after, is_error_echo

KEY="fake-gemini-test-only"
def output(text):
    return {"status":"completed","steps":[{"type":"thought","content":[{"type":"text","text":"private reasoning"}]},
              {"type":"model_output","content":[{"type":"text","text":text}]}]}
def sse(*events):
    return "".join("data: "+json.dumps(event)+"\n\n" for event in events)
def delta(text):return {"event_type":"step.delta","delta":{"type":"text","text":text}}
def completed(status="completed"):return {"event_type":"interaction.completed","interaction":{"status":status}}
def messages(system="Answer directly"):
    return [{"role":"system","content":system},{"role":"user","content":"Question"}]
class GeminiTests(unittest.TestCase):
    def test_stream_text_only_and_close(self):
        def handler(request):
            self.assertEqual(request.headers["x-goog-api-key"],KEY)
            self.assertNotIn(KEY,str(request.url))
            payload=json.loads(request.content)
            self.assertEqual(payload["model"],"gemini-helium")
            self.assertEqual(payload["input"],"Question")
            self.assertFalse(payload["store"])
            return httpx.Response(200,text=sse({"event_type":"step.delta","delta":{"type":"thought","text":"not public"}},delta("Hello "),delta("world"),completed()))
        client=GeminiClient(KEY,transport=httpx.MockTransport(handler))
        stream=client.create(model="gemini-helium",messages=messages(),stream=True)
        chunks=list(stream)
        self.assertEqual("".join(c.choices[0].delta.content or "" for c in chunks),"Hello world")
        self.assertEqual(chunks[-1].choices[0].finish_reason,"stop")
        self.assertTrue(stream.closed)
    def test_incomplete_or_broken_stream_is_not_success(self):
        client=GeminiClient(KEY,transport=httpx.MockTransport(lambda _:httpx.Response(200,text=sse(delta("part"),completed("incomplete")))))
        self.assertEqual(list(client.create(model="gemini-helium",messages=messages(),stream=True))[-1].choices[0].finish_reason,"length")
        client=GeminiClient(KEY,transport=httpx.MockTransport(lambda _:httpx.Response(200,text=sse(delta("part")))))
        with self.assertRaises(GeminiProviderError):
            list(client.create(model="gemini-helium",messages=messages(),stream=True))
    def test_429_pre_stream_and_sanitization(self):
        client=GeminiClient(KEY,transport=httpx.MockTransport(lambda _:httpx.Response(429,json={"error":{"message":KEY,"details":[{"@type":"type.googleapis.com/google.rpc.RetryInfo","retryDelay":"2s"}]}})))
        with self.assertRaises(GeminiProviderError) as ctx:client.create(model="gemini-helium",messages=messages(),stream=True)
        self.assertEqual(retry_after(ctx.exception),2)
        notice=provider_error(ctx.exception,"gemini")
        self.assertIn("Gemini API rate limit",notice);self.assertNotIn(KEY,notice)
        self.assertTrue(is_error_echo(notice))
    def test_structured_review(self):
        def handler(request):
            payload=json.loads(request.content)
            self.assertIn("claims",payload["response_format"]["schema"]["properties"])
            return httpx.Response(200,json=output('{"status":"pass","issues":[],"claims":[]}'))
        client=GeminiClient(KEY,transport=httpx.MockTransport(handler))
        result=client.create(model="gemini-helium",messages=messages("Review the DRAFT against the evidence."),stream=False)
        self.assertEqual(json.loads(result.choices[0].message.content)["status"],"pass")
    def test_voice_wav_and_original_language(self):
        buf=io.BytesIO()
        with wave.open(buf,"wb") as wav:
            wav.setnchannels(1);wav.setsampwidth(2);wav.setframerate(24000);wav.writeframes(b"\x00\x00"*240)
        raw=buf.getvalue()
        def tts(request):
            p=json.loads(request.content)
            self.assertEqual(p["generation_config"]["speech_config"],[{"voice":"Kore"}])
            self.assertIn("Telugu",p["input"][0]["content"][0]["annotations"][0]["style"])
            self.assertEqual(p["response_format"]["mime_type"],"audio/wav")
            return httpx.Response(200,json={"status":"completed","steps":[{"type":"model_output","content":[{"type":"audio","data":base64.b64encode(raw).decode()}]}]})
        self.assertEqual(base64.b64decode(synthesize("నమస్కారం","te-IN","female",.9,KEY,transport=httpx.MockTransport(tts))["data"]),raw)
        def stt(request):
            p=json.loads(request.content)
            self.assertEqual(p["input"][1]["mime_type"],"audio/webm")
            self.assertFalse(p["store"])
            return httpx.Response(200,json=output("నమస్కారం"))
        self.assertEqual(transcribe(b"test","webm","Telugu",KEY,transport=httpx.MockTransport(stt)),"నమస్కారం")
    def test_workspace_gemini_general_and_research(self):
        w=Workspace();calls=[]
        def handler(request):
            payload=json.loads(request.content);calls.append(payload)
            if payload.get("stream"):return httpx.Response(200,text=sse(delta("Python is a programming language."),completed()))
            if "search query planner" in payload["system_instruction"]:
                return httpx.Response(200,json=output('{"intent":"general","queries":[]}'))
            return httpx.Response(200,json=output('{"status":"pass","issues":[],"claims":[]}'))
        def req(path,method="GET",body=None):
            return w.dispatch({"id":uuid.uuid4().hex,"path":path,"method":method,"body":body},gemini_key=KEY)
        with patch("workspace.Groq",side_effect=AssertionError("Groq should not run")),patch("workspace.GeminiClient",side_effect=lambda key,**kw:GeminiClient(key,transport=httpx.MockTransport(handler),**kw)):
            cid=req("/api/chats","POST")["body"]["id"]
            r=req(f"/api/chats/{cid}/generate","POST",{"question":"What is Python?","provider":"gemini","generation_mode":"advanced","workspace_mode":"research"})
            self.assertEqual(r["status"],200)
            for _ in range(300):
                msg=req(f"/api/chats/{cid}/progress/{r['body']['id']}")["body"]
                if msg["status"]!="generating":break
                time.sleep(.02)
            self.assertEqual(msg["status"],"done",msg)
            self.assertEqual(msg["content"],"Python is a programming language.")
            self.assertEqual(msg["metrics"]["provider"],"Gemini")
            self.assertTrue(any("Research mode" in call["system_instruction"] for call in calls))
            self.assertNotIn(KEY,json.dumps(req("/api/state")))
            self.assertNotIn(KEY,json.dumps(req(f"/api/chats/{cid}")))
    def test_local_greeting_without_key(self):
        w=Workspace()
        cid=w.dispatch({"id":uuid.uuid4().hex,"path":"/api/chats","method":"POST"})["body"]["id"]
        r=w.start(cid,{"question":"Hello","provider":"gemini"},"","")
        for _ in range(100):
            m=w._find(cid,r["id"])
            if m["status"]!="generating":break
            time.sleep(.01)
        self.assertEqual(m["content"],"Hello! How can I help you today?")
        self.assertEqual(m["metrics"]["provider_requests"],0)
if __name__=="__main__":unittest.main()
