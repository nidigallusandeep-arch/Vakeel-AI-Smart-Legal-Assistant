# Voice Fix: Mac local mode

## Run (recommended)
1. Extract the complete ZIP into Downloads.
2. Stop your old Streamlit app with Ctrl+C.
3. In Terminal:

```bash
cd ~/Downloads/Vakeel_AI_Voice_Fix
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp -n .env.example .env
nano .env
```

Set your own `GEMINI_API_KEY` and `GEMINI_MODEL=gemini-3.8-flash`, `GEMINI_TRANSCRIBE_MODEL=gemini-3.8-flash`. Save and exit Nano. Never share your API key. If you already have a working .env in Vakeel_AI_Fast, you can copy it instead; update transcription model if needed.

```bash
python run_voice.py
```

Open **http://127.0.0.1:8501** in Chrome (recommended), or Zen if it supports microphone and audio. Do not open the old Streamlit tab. The direct launcher uses a localhost-only server, no external listener. Conversations and uploaded evidence are held in its process memory, not imported from previous Streamlit sessions. It uses the identical workspace RAG implementation and interface.

## Test Listen
Settings → Language English → Speech engine Automatic · local voice first → Test voice.
On a Mac, local TTS uses installed Apple voices, without Gemini or Groq TTS requests. Settings may retain an older hosted voice choice; explicitly choose Automatic, then Save. If audio is ready but autoplay is blocked, press **Play** on the visible audio control. Check Mac output volume and that the tab isn't muted. Run `say "Hello, this is a voice test."` in Terminal to test the OS voice independently of the app. For Telugu/Hindi, select an installed matching voice; if unavailable, use an accessible Gemini neural voice with consent. Voice gender is best effort according to installed voices.

## Test Voice chat
- Have an active Gemini API key (needed for actual microphone transcription and most general questions).
- Allow Chrome or Zen at macOS **System Settings → Privacy & Security → Microphone**; also allow the microphone for the site's address.
- Click Voice chat; confirm microphone and any hosted speech consent. Wait for the greeting, then say "What is the Right to Education in India?" and pause for about 1.5 seconds. The mic closes during playback, and opens again after the complete spoken answer. Use the mic Send control if silence detection is unavailable.
- If the browser blocks automatic audio playback, press Play on the player's visible controls. After audio finishes, the conversation can resume.
- Click End voice chat to stop. If the provider rejects speech transcription, check the model and key; the UI displays the provider error. A local voice does not make transcription offline or unlimited.

## Streamlit cloud
`python -m streamlit run app.py` still works as a text/chat entry point. Its voice controls use device or explicitly consented hosted speech, not the Mac-local synth. If the embedded component microphone is blocked, use the direct launcher locally. The local-only launcher is not intended as an Internet deployment.

## Changes and limitations
- Direct localhost RPC transport uses existing retrieval, streaming, chat/history and legal-review logic. It rejects cross-origin requests, unexpected Host headers and oversized JSON. No private .env is served as a static asset.
- Local Mac text-to-speech converts a short-lived local AIFF file to a WAV, cleans up temp files, and never sends the text to a TTS API. Speech engine defaults to Automatic for new settings.
- Native browser audio controls, a manual Play fallback, and stop/cleanup handling. Hosted speech falls back to local Mac speech when configured, else the device voice. Microphone content is sent only with explicit consent.
- PCM16 mono 16 kHz WAV capture/normalization reduces browser codec problems; if PCM recording/decoding fails, the original recorded audio format is retained.
- Browser and Mac audio permissions, installed language voices, actual audio hardware and live API access are outside the test environment. There is no guarantee of a response for every voice question or of uninterrupted playback. The tests use mock speech/API responses, along with actual localhost HTTP and WAV encoding.
