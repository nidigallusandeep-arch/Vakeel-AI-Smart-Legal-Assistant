"""HTTP integration for the direct launcher; mock only the Apple speech command."""
import base64
import http.client
import json
from pathlib import Path
import threading
import time
import unittest
import uuid
from unittest.mock import patch
import wave
import mac_voice
from run_voice import LocalServer

class LocalVoiceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=LocalServer(0)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.thread.join(timeout=2)
    def http(self,method,path,body=None,headers=None):
        conn=http.client.HTTPConnection("127.0.0.1",self.server.server_port,timeout=10)
        try:
            conn.request(method,path,body=body,headers=headers or {})
            response=conn.getresponse()
            return response.status,dict(response.getheaders()),response.read()
        finally:conn.close()
    def rpc(self,path,method="GET",body=None,headers=None):
        data=json.dumps({"id":uuid.uuid4().hex,"path":path,"method":method,"body":body})
        status,_,raw=self.http("POST","/rpc",data,{"Content-Type":"application/json","X-Vakeel-Local":"1",**(headers or {})})
        return status,json.loads(raw)
    def test_real_static_and_microphone_policy(self):
        code,headers,html=self.http("GET","/")
        self.assertEqual(code,200);self.assertIn("microphone=(self)",headers["Permissions-Policy"])
        self.assertIn(b'voice-player',html);self.assertIn(b'voice-wav.js',html)
        self.assertEqual(self.http("GET","/../.env")[0],404)
        self.assertEqual(self.http("GET","/",headers={"Host":"evil.example"})[0],403)
    def test_direct_rag_without_api_key(self):
        _,state=self.rpc("/api/state")
        self.assertTrue(state["body"]["standalone"])
        _,chat=self.rpc("/api/chats","POST")
        cid=chat["body"]["id"]
        _,turn=self.rpc(f"/api/chats/{cid}/generate","POST",{"question":"What is the Right to Education in India?","provider":"gemini"})
        mid=turn["body"]["id"]
        for _ in range(100):
            _,status=self.rpc(f"/api/chats/{cid}/progress/{mid}")
            if status["body"]["status"]!="generating":break
            time.sleep(.05)
        self.assertEqual(status["body"]["status"],"done")
        self.assertIn("6 to 14", status["body"]["content"])
        self.assertEqual(status["body"]["metrics"]["provider_requests"],0)
    def test_local_audio_endpoint_and_cross_origin_rejection(self):
        with patch("run_voice.synthesize_local",return_value={"data":"dGVzdA==","mime":"audio/wav"}) as speech:
            status,result=self.rpc("/api/speech","POST",{"provider":"mac","text":"Hello","locale":"en-IN","consent":True})
            self.assertEqual(status,200);self.assertEqual(result["status"],200);speech.assert_called_once()
            _,result=self.rpc("/api/speech","POST",{"provider":"mac","text":"Hello","locale":"en-IN","consent":False})
            self.assertEqual(result["status"],400)
            status,_=self.rpc("/api/speech","POST",{},{"Origin":"http://evil.example"})
            self.assertEqual(status,403)
    def test_mock_macos_binary_and_cleanup(self):
        files=[]
        def simulate(args,**kwargs):
            self.assertNotIn("shell",kwargs)
            if str(args[0])==str(mac_voice.SAY):
                src=Path(args[args.index("-f")+1]);files.append(src.parent)
                self.assertEqual(src.read_text(),"Hello")
                Path(args[args.index("-o")+1]).write_bytes(b"aiff")
            else:
                with wave.open(str(args[-1]),"wb") as w:
                    w.setnchannels(1);w.setsampwidth(2);w.setframerate(22050);w.writeframes(b"\x00\x00"*100)
        with patch("mac_voice.available",return_value=True),patch("mac_voice.installed_voices",return_value=(("Samantha","en-us"),)),patch("mac_voice.subprocess.run",side_effect=simulate):
            response=mac_voice.synthesize_local("Hello","en-IN")
            self.assertEqual(response["mime"],"audio/wav")
            self.assertTrue(base64.b64decode(response["data"]).startswith(b"RIFF"))
        self.assertTrue(files and not files[0].exists())
        self.assertIsNone(mac_voice.choose((("Samantha","en-us"),),"te-IN","female"))
