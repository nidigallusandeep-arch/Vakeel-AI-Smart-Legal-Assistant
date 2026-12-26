# Vakeel AI — Premium Legal Workspace
An educational Indian-law RAG assistant. The frontend adapts your DataScienceGPT workspace layout: light-first mint/emerald theme, legal logo, 15 legal-topic cards, a collapsible conversation sidebar, search, settings, dark mode, bottom chat input, voice controls, safe Markdown rendering, and sources.

## Run on your MacBook
Extract the ZIP to Downloads.
```bash
cd ~/Downloads/Vakeel_AI_Voice
python3 -m venv myenv
source myenv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
Enter a Groq API key in Settings, or configure it locally in .env (see .env.example). Select an available chat model. Keep real keys out of GitHub.

## How the UI works
The Streamlit app serves a local custom-component frontend, not an iframe pointed at 127.0.0.1 or another HTTP server. The component sends bounded requests back to the Streamlit Python session. Generation runs in a background thread and the component polls text changes, providing progressive output and a Stop button. Stop is cooperative: an in-flight model request can take time to finish. Conversation state, uploaded documents and jobs are scoped to one Streamlit session; they are not persisted after the server/session ends or necessarily after refresh. Browser local storage holds non-secret preferences only. API keys are not stored in local storage or conversation history.

## Hands-free voice conversation
Click **Voice chat** once, approve recording and Groq transcription, and grant microphone permission in the browser. Speak a question and pause for about 1.5 seconds. Web Audio estimates the speech level and automatically ends a turn after silence. Groq transcribes the recording and the RAG assistant generates a response. Browser speech synthesis reads the answer in segments; after speech finishes, the microphone opens for the next question. **End voice chat** stops recording/playback and requests cancellation of ongoing generation. If the page becomes hidden, voice mode stops. Idle microphone turns end after about 12 seconds without speech and each recording is bounded to 45 seconds. Press the mic's Send button if automatic detection does not work. The standalone mic supports one-shot dictation without automatically restarting the conversation.
 
Speech uses the device/browser voice library. Select English, Telugu or Hindi in Settings. A matching Telugu/Hindi installed voice is required for automatic spoken replies; browser audio/autoplay and microphone iframe permissions vary. If speech playback fails, voice mode stops rather than listening while a reply may still be playing. Press Listen for manual replay, or use the native_app.py fallback for microphone access. There is no hidden always-on recorder. Audio already submitted to Groq cannot be recalled; don't share confidential material. This is sequential turn-taking, not full-duplex interruption.
 
## Main features
- RAG with BM25 and exact statute/abbreviation matching. Optionally install `python -m pip install -r requirements-semantic.txt` and choose hybrid retrieval in Settings for multilingual sentence-transformer/FAISS retrieval. If missing or unavailable, uses BM25.
- The dataset includes the lightweight 4.26 MB ZIP (34 source PDFs / 4,239 extracted page records).
- Answer beyond the knowledge base is enabled by default. Unsourced general answers are labeled and unsupported legal specifics must not be invented.
- Upload up to four text-based PDFs (8 MB total). Choose private or both, and explicitly consent to sharing retrieved private snippets with Groq. Documents are session-scoped, not separated by chat in the premium UI. Remove uploaded documents to clear the private index. The older native_app.py uses per-conversation uploads.
- Mic records audio; pause or click Send to transcribe and submit automatically, after consent. If browser microphone permission on the custom component is unavailable, run `python -m streamlit run native_app.py` as an alternative. Voice chat automatically alternates microphone capture and browser speech synthesis, with Listen on messages. Speech voices, autoplay and recording support depend on browser/device. Not a full-duplex voice call.
- Rename, delete, search conversations; edit and regenerate previous turns. Copy response and code.

## Streamlit Community Cloud
Push all project files (including cloud_ui/ and data/) to GitHub, choose main branch and app.py on Streamlit Community Cloud. Configure Secrets:
```toml
GROQ_API_KEY = "your-own-key"
GROQ_MODEL = "openai/gpt-oss-120b"
```
Do not expose a production key publicly without authorization/rate limits. Keep testing deployments private. The free cloud memory budget may not support optional embedding indexing; default BM25 is lightweight.

## Legal and privacy limits
Educational prototype only. The supplied corpus is not a complete or legally validated current-law database. Verify statute versions, effective dates, jurisdiction, and authoritative text. Citation IDs indicate retrieved passages rather than independently validated legal claims. Avoid sensitive uploads and check external provider processing and retention policies. Before public use, add authentication, access and rate limits, professional legal evaluation, monitoring and privacy safeguards. Do not enter confidential legal documents without appropriate authorization.

## Tests
```bash
PYTHONPATH=. python -m unittest discover -s tests -v
node tests/test_cloud_frontend.cjs
node tests/test_voice_detector.cjs
node tests/test_voice_loop.cjs
```
Tests use a provider substitute, not a live credential. Microphone, speech, full browser layout and cloud runtime must still be tested by the user.
