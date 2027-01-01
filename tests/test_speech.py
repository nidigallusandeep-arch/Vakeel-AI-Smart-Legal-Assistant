import io
import json
import unittest
import uuid
from unittest.mock import patch
from speech_core import synthesize
from workspace import Workspace
from rag_core import make_messages

class SpeechTests(unittest.TestCase):
    def test_groq_english(self):
        wav=b"RIFF"+b"\x00"*4+b"WAVE"+b"sample"
        with patch("speech_core.urlopen",return_value=io.BytesIO(wav)) as call:
            r=synthesize("groq","Hello","en-IN","female",.9,groq_key="test-only")
            self.assertEqual(r["mime"],"audio/wav")
            self.assertEqual(json.loads(call.call_args.args[0].data)["model"],"canopylabs/orpheus-v1-english")
        with self.assertRaises(ValueError):synthesize("groq","నమస్కారం","te-IN","female",.9,groq_key="test-only")
        with self.assertRaises(ValueError):synthesize("groq","a"*181,"en-IN","male",.9,groq_key="test-only")

    def test_azure_telugu_escape_and_locale(self):
        with patch("speech_core.urlopen",return_value=io.BytesIO(b"ID3fake-audio")) as call:
            r=synthesize("azure","తెలుగు <break/> & text","te-IN","female",.9,azure_key="test-only",azure_region="centralindia")
            req=call.call_args.args[0]
            self.assertIn("te-IN-ShrutiNeural",req.data.decode())
            self.assertIn("&lt;break/&gt; &amp;",req.data.decode())
            self.assertEqual(r["mime"],"audio/mpeg")
        with self.assertRaises(ValueError):synthesize("azure","x","te-IN","female",.9,azure_key="test-only",azure_region="evil.example")

    def test_consent_limits_and_no_key_exposure(self):
        w=Workspace()
        def req(body):
            return w.dispatch({"id":uuid.uuid4().hex,"path":"/api/speech","method":"POST","body":body},server_key="test-only")
        b={"provider":"groq","text":"Hello","locale":"en-IN","rate":.9,"consent":False}
        with patch("workspace.synthesize",return_value={"data":"test","mime":"audio/wav"}) as f:
            self.assertEqual(req(b)["status"],400);f.assert_not_called()
            b["consent"]=True
            for _ in range(24):self.assertEqual(req(b)["status"],200)
            self.assertEqual(req(b)["status"],429)
            self.assertEqual(f.call_count,24)
        self.assertTrue("spoken conversation" in make_messages("Hello",[],"English","Simple",voice_mode=True)[0]["content"])

if __name__=="__main__":unittest.main()
