import os
import unittest
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace as NS
from streamlit.testing.v1 import AppTest
from rag_core import make_messages

class TestGeneral(unittest.TestCase):
    def test_prompt(self):
        p=make_messages("What is Python?",[],"English","Simple")
        self.assertIn("general non-legal questions",p[0]["content"])
        self.assertIn("Do not state unsupported legal requirements",p[0]["content"])
        self.assertIn("Strict knowledge-base mode",make_messages("?",[],"English","Simple",allow_general=False)[0]["content"])
    def test_no_match_general_and_strict(self):
        calls=[]
        class Provider:
            def __init__(self,**kwargs):
                self.chat=NS(completions=NS(create=self.create))
            def create(self,**kwargs):
                calls.append(kwargs)
                return iter([NS(choices=[NS(delta=NS(content="General test-only answer [S99]"))])])
        with patch.dict(os.environ,{"GROQ_API_KEY":"test-only-key"}),patch("groq.Groq",Provider):
            app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/"native_app.py"),default_timeout=60).run()
            app.chat_input[0].set_value("zxqwvrt lkjqasdf").run()
            self.assertFalse(app.exception)
            answer=app.session_state["chats"][app.session_state["active"]]["messages"][-1]
            self.assertEqual(answer["answer_mode"],"general")
            self.assertEqual(answer["sources"],[])
            self.assertNotIn("[S99]",answer["content"])
            self.assertEqual(len(calls),1)
            next(x for x in app.checkbox if x.label=="Answer beyond the knowledge base").uncheck().run()
            app.chat_input[0].set_value("zxqwvrt lkjqasdf").run()
            self.assertFalse(app.exception)
            self.assertEqual(len(calls),1)
            answer=app.session_state["chats"][app.session_state["active"]]["messages"][-1]
            self.assertEqual(answer["answer_mode"],"strict")
            self.assertIn("could not find",answer["content"])
if __name__=="__main__":unittest.main()
