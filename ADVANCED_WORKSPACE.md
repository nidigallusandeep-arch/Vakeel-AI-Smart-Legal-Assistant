# Vakeel AI — Advanced real-time workspace

Complete project update for the existing Streamlit app. Keep the old folder as a backup; run this new folder separately.

## Run on Mac

```bash
cd ~/Downloads/Vakeel_AI_Advanced
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp -n .env.example .env
nano .env
```

Set `GROQ_API_KEY` to your own newly created key. Choose a chat model that is available to your Groq account (the example uses `openai/gpt-oss-120b`). Never commit the real key.

Save in Nano with Ctrl+O, Enter, Ctrl+X. Run:

```bash
python -m streamlit run app.py
```

Open http://localhost:8501. Keep the terminal process running. The bundled reference dataset is included; no separate download is necessary. A few supported source-backed definitions work without a key in Fast + Simple + Official mode. Other generation requires valid credentials and provider quota.

## New workspace features

- The existing green legal workspace is preserved, with responsive light/dark layouts and a redesigned composer.
- Activity inspector: actual elapsed generation time, request attempts, timeline, retrieval counts, cited passages, route, engine and review status. Metrics are **not** legal-confidence scores.
- Source inspector: clickable citations, literal source excerpts, PDF page and source link where provided.
- Searchable library of public reference records and session-only uploaded document metadata.
- Pin/unpin, search, rename/delete, and Markdown export of the current conversation.
- Quick Fast/Advanced mode switch and PDF upload. Uploads require explicit consent before relevant text is sent to the LLM provider.
- Live draft preview for eligible general questions; legal answers display live processing progress but release response text only after review or the source-backed fallback.
- When the provider supplies a short known retry time (up to 30 seconds), the enabled cooldown option waits and retries once per answer. Unknown and long limits remain visible errors. Disabling the option stops automatic retries in this UI. No quota bypass.
- Voice chat, dictation, read aloud, and English/Telugu/Hindi settings are retained. Browser permissions and compatible voices/provider credentials are required for audio.
- Existing optional FAISS/hybrid retrieval, LangGraph review, legal date checks, and source fallbacks are retained.

## Try these questions

- What are fundamental rights?
- What are my consumer rights in India?
- What legal protections are available against domestic violence?
- Explain the difference between BNS and BNSS.
- What is machine learning? (general information, no legal citation expected)

Use Fast with three passages for ordinary questions. Advanced sends additional requests and can be slower. No promise of a complete or correct answer for every possible question. Private documents are not current authoritative legal sources. The provided legal dataset consists of selected reference snapshots, not a live web or comprehensive legal database. Consult qualified legal help for actual disputes.

## Evaluation and verification

```bash
PYTHONPATH=. python -m unittest discover -s tests -v
python evaluate_retrieval.py
```

Measured in development: 113 existing Python tests and 5 new Python tests passed; 5 JavaScript simulation suites passed, including voice, cloud bridge, and progressive events. The 7-question curated retrieval benchmark (against the supplied snapshot) found all expected pages in the top three passages: hit rate@3 1.000, mean page recall@3 1.000, MRR@3 0.905. This is a small smoke benchmark, not a held-out evaluation of legal answer correctness.

JavaScript syntax and Streamlit startup were checked. A real browser rendering/playback test could not be performed in this environment because its local Chromium binary was unavailable. Provider and audio tests use mocks, not live Groq or real microphones.

## Cloud (optional)

Upload the project sources and included dataset to your own repository after reviewing the changes. Keep `.env`, `.venv`, and `.streamlit/secrets.toml` ignored. In Streamlit Community Cloud, use `app.py` as the entry point and put the fresh key in the app's Secrets. This project does not start a second localhost server. No repository push or cloud deployment has been performed in this update.
