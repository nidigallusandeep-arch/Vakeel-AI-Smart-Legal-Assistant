# Vakeel AI — Fast Gemini Workspace

## 1. Run the complete project on Mac

Unzip Vakeel_AI_Voice_Fix.zip in Downloads. Keep your previous folder as a backup. Stop any old Streamlit instance with Ctrl+C.

```bash
cd ~/Downloads/Vakeel_AI_Voice_Fix
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp -n .env.example .env
nano .env
```

Create a fresh Gemini API key at https://aistudio.google.com/apikey .
Set your own key in the .env file in the project root, beside app.py:

```env
GEMINI_API_KEY=YOUR_NEW_KEY
GEMINI_MODEL=gemini-3.8-flash
GEMINI_TTS_MODEL=gemini-3.8-flash-lite-tts
GEMINI_TRANSCRIBE_MODEL=gemini-3.8-flash
```

Press Ctrl+O, Enter and Ctrl+X to save Nano. Never paste your key into chat, screenshots or GitHub. Revoke any previously exposed keys. Model access and usage limits depend on your Google project; configure accessible compatible model IDs if needed.

```bash
python run_voice.py
```

Open http://127.0.0.1:8501 in Chrome or Zen. For local use, the new launcher removes the Streamlit iframe. For cloud deployment, app.py remains the entry point. In Settings, choose Google Gemini and verify Model ID is gemini-3.8-flash, save, choose Automatic or Mac system voice and use Test voice (no hosted TTS key required for an installed Mac voice). For neural Telugu/Hindi speech, select Gemini if your installed OS voices are unavailable; this needs voice-model access. If the provider key is already in .env, leave the password field empty. Allow microphone and audio permissions. Use Chrome if your browser blocks the embedded recorder or playback.

## 2. Try Chat and Research

- Chat: fast, source-backed local definitions, and one-request streaming for narrowly scoped general educational questions. Other questions continue through the reviewed pipeline. General non-legal draft text is marked before completion.
- Research: deeper query planning, more evidence and detailed structured report with reviewed legal claims. Click Activity for actual steps and timings. Export saves the conversation as Markdown.
- Legal claims are only displayed after evidence review; unsupported drafts are withheld. This is not a live-web search service or an independent legal verification service.
- Voice chat: greeting, record, automatically submit after silence, generate answer, speak, then listen again. Gemini neural speech may require paid access; if unavailable, device voice is the fallback. Available speech voices and microphone permission vary with device/browser.

Try: "What is the Right to Education in India?" (local source, no API key), "What is Python?" (live general answer), "What are fundamental rights in India?" or "Explain how a RAG chatbot works." For a research scenario: "My landlord has not returned my deposit. What documents should I gather, and what questions should I ask an advocate?"

## 3. Streamlit Community Cloud

Upload this project into your existing repository (exclude .env, .venv, and secrets.toml). Use app.py as the entry point. Add the four GEMINI settings from above in Streamlit Cloud Secrets, using TOML quoted values. A Groq key is optional, and Groq is never automatically selected on quota failure. Cloud access and quotas remain subject to your provider. No cloud deployment was made for this ZIP.

## 4. Test
```bash
PYTHONPATH=. python -m unittest discover -s tests -v
node tests/test_studio_ui.cjs
node tests/test_voice_loop.cjs
python evaluate_retrieval.py
```

The included dataset is a source snapshot, not a current legal updating service. Native_app.py and the historical notebook are older Groq-based alternatives; run **app.py** for the new Gemini UI and voice workflow.
