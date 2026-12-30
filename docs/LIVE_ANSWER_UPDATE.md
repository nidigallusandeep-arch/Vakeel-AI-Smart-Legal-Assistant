# Vakeel AI — live answer and evidence retrieval update

Based on Vakeel_AI_Source_Answer_Update. Retains the existing Streamlit
workspace, Groq models, hybrid retrieval, LangGraph answer review, voice,
themes, uploaded document isolation and rate-limit handling.

## What changed

- Exact statutory definition matches now take priority for simple definition
  questions. For the reported question "What are my consumer rights in India?",
  the actual bundled source passages on PDF pages 3 and 4 are retrieved first,
  rather than incidental consumer council references on later pages.
- The answer and revision prompts encourage direct, concise, source-supported
  explanations, with no additional unsupported advice or unrelated sections.
- When review rejects a draft, exact available statutory excerpts are shown for
  eligible definition questions, explicitly as source wording, not a model
  answer or verified legal conclusion. No rejected prose is disclosed; no
  unsupported legal claim is generated. Other questions retain safe fallback.
- Actual streamed character counts update the live drafting status while
  review is pending. Answer text is displayed only after review accepts it.
  This is intentionally not unreviewed token-by-token legal text playback.
- General non-legal questions retain general knowledge mode. Strict mode
  and private-source controls remain unchanged.

## Run locally (macOS)

Extract the ZIP to Downloads. A fresh folder is safer than overwriting the
existing project, because any uncommitted local edits are not included.

```sh
cd ~/Downloads/Vakeel_AI_Live_Answer_Update
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp -n .env.example .env
nano .env
```

Set a valid newly rotated GROQ_API_KEY and the model in .env; do not commit
this file. In the Nano editor use Ctrl+O, Enter, Ctrl+X. Then:

```sh
PYTHONPATH=. python -m unittest discover -s tests -p test_live_retrieval.py -v
python -m streamlit run app.py
```

Open http://localhost:8501. In Settings, choose English, Simple explanation,
Fast and 3 relevant passages; test the reported consumer rights question.
Try Advanced for complex requests and optional semantic retrieval if installed.
If Groq returns 429, respect the retry/reset time. Never expose an API key.

## Validation

27 retrieval/guard regression tests passed using the actual bundled corpus
(5 new live retrieval tests, 10 original RAG tests, 12 labour-accuracy tests).
Python syntax compilation and JavaScript syntax checks completed.
The environment did not have Streamlit, Groq or LangGraph installed, and no
live Groq key was used. The live provider/Streamlit end-to-end path has not
been exercised. The update cannot promise an answer to every legal question
or guarantee current legal correctness; evidence and provider availability
remain necessary.
