# Vakeel AI — Real-time workspace update

This complete project retains the existing Vakeel AI premium Streamlit
workspace, legal topic cards, conversation search/history, theme, voice controls,
document upload and response preferences.

## Run on macOS

Unzip the archive. In Terminal:

```bash
cd ~/Downloads/Vakeel_AI_RealTime
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp -n .env.example .env
nano .env
```

Set your own new key in the project's root `.env` file, not inside the dataset:

```dotenv
GROQ_API_KEY=YOUR_NEW_GROQ_API_KEY
GROQ_MODEL=openai/gpt-oss-120b
```

Use a model ID enabled in your Groq account. Save in nano with Ctrl+O,
Enter, then Ctrl+X. Then run:

```bash
python -m streamlit run app.py
```

Open http://localhost:8501 (or the local URL printed by Streamlit).
Keep the terminal running while using the app.

## What's improved

- Actual provider streaming for general educational chat: transient, explicitly
  labeled general draft previews are delivered through the component bridge as
  tokens arrive. They are separate from stored answers and are cleared on
  completion, error or stop. Only questions positively classified as non-legal
  locally and by the selected plan qualify for this preview.
- Legal requests display real generation progress, then the checked answer.
  Unreviewed legal conclusions are not flashed on screen or read aloud.
- The full Part III contents from the bundled Constitution provide group names
  and Article numbers across both original PDF pages (5 and 6). Narrow Fast /
  Simple educational overview requests can be answered directly from these
  sources without any Groq call, in English, Telugu or Hindi.
- Exact public-source consumer-rights list in English can also be returned
  locally without using Groq. Existing eight local statute definitions remain.
- Bare Article 21/21A and similar explicit constitutional Article questions
  prioritize operative text rather than incidental mentions or contents pages.
- Domestic-violence protections overview retrieves selected opening paragraphs
  of the actual sections on three source pages. Their omissions are explicitly
  marked; the full statute and applicable conditions are still needed.
- For narrow overview requests during a provider 429, show an available
  reference-only fallback where possible, plus the retry cooldown. No automatic
  key/model rotation or quota bypass is used. Other failed requests remain errors.
- General question routing avoids incidental matches to legal words for common
  non-legal educational topics. The provider can answer other topics using
  general knowledge, with limitations and no invented legal citations.
- The app recognizes the copied 429 error text rather than treating it as
  a question. Retry is disabled until the cooldown expires.
- Existing answer review, source isolation, upload consent, bounded retries,
  citation filtering, and local-session history remain in place.

## Example questions

1. What are fundamental rights?
2. What are my consumer rights in India?
3. What is Article 21A?
4. What legal protections are available against domestic violence?
5. What is Python?
6. What is quantum computing?
7. Explain more. (after a clear topic)

For quick answers choose Fast, Simple explanation and 3 passages.
For fuller legal questions choose Advanced and more passages. Optional
semantic/hybrid retrieval requires `python -m pip install -r requirements-semantic.txt`;
the default BM25 engine works without the large embedding model.

## Verification

```bash
PYTHONPATH=. python -m unittest discover -s tests -v
```

If Node.js is installed:

```bash
for f in tests/*.cjs; do node "$f"; done
```

Tests cover the actual bundled reference corpus, mocked Groq responses,
rate-limit behavior, the native Streamlit testing harness, and simulated
component transport/voice flows. The private provider key is not included.
No live Groq answer or actual device microphone/speaker quality has been
verified. The bundled references are snapshots, not automated current-law
research. Live response generation is not live web search; the app should
not provide a definitive answer when evidence is inadequate. A local
source overview draws on headings or statutory excerpts, not a case-specific
legal opinion. Language support and source coverage are not a guarantee that
every question can be answered accurately.

## Streamlit Community Cloud

Push this project's code and bundled dataset to your own Git repository
after checking the changes. Do not push `.env` or `.streamlit/secrets.toml`.
Select `app.py` as the entry point and set GROQ_API_KEY and GROQ_MODEL
in the deployment's Secrets. No additional localhost HTTP server is needed.

Release checks: 113 Python tests passed, including the new corpus and
real-time regression tests; JavaScript transport and simulated voice tests
passed. These are offline/mock checks, not proof of live provider reliability
or legal accuracy for every user question.
