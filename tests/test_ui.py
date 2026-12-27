"""Smoke tests. Uses a test-only Groq substitute; no network or real credentials."""
import os
import json
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch
import unittest
from streamlit.testing.v1 import AppTest

class FakeGroq:
    def __init__(self,**kwargs):
        self.chat=NS(completions=NS(create=self.create))
    def create(self,**kwargs):
        if "search query planner" in kwargs["messages"][0]["content"]:
            return NS(choices=[NS(message=NS(content=json.dumps({"intent":"legal","queries":["consumer protection"]})))])
        if not kwargs["stream"]:
            return NS(choices=[NS(message=NS(content=json.dumps({"status":"pass","issues":[],"claims":[{"claim":"Test-only claim","sources":["S1"],"verdict":"supported"}]})))])
        assert kwargs["stream"] is True
        assert "consumer" in kwargs["messages"][-1]["content"].lower()
        return iter([NS(choices=[NS(delta=NS(content="Test-only response "))]),NS(choices=[NS(delta=NS(content="[S1]"))])])

class UITests(unittest.TestCase):
    def test_chat_generation_and_navigation(self):
        path=Path(__file__).resolve().parents[1]/"native_app.py"
        with patch.dict(os.environ,{"GROQ_API_KEY":"test-only-key"}),patch("groq.Groq",FakeGroq):
            at=AppTest.from_file(str(path),default_timeout=60).run()
            self.assertFalse(at.exception)
            at.chat_input[0].set_value("What is consumer protection?").run()
            self.assertFalse(at.exception)
            self.assertEqual(len(at.session_state["chats"][at.session_state["active"]]["messages"]),2)
            self.assertIn("Test-only response",at.session_state["chats"][at.session_state["active"]]["messages"][-1]["content"])
            old=at.session_state["active"]
            next(b for b in at.button if "New conversation" in b.label and "＋" in b.label).click().run()
            self.assertFalse(at.exception)
            self.assertNotEqual(old,at.session_state["active"])
            self.assertEqual(len(at.session_state["chats"]),2)
            next(b for b in at.button if b.label=="Delete conversation").click().run()
            self.assertFalse(at.exception)
            self.assertEqual(len(at.session_state["chats"]),1)
            self.assertEqual(old,at.session_state["active"])
if __name__=="__main__":unittest.main()
