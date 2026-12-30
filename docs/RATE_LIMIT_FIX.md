# Vakeel AI — Groq 429 fix
Updated 30 December 2026 from Vakeel_AI_Live_Answer_Update(1).zip.

## What was wrong?
The provider reported a temporary retry delay of approximately 20 seconds. The existing
BudgetClient in api_budget.py automatically retried only delays of 10 seconds or less.
It returned the 429 message immediately for the observed 20-second limit. Groq itself
enforces the rate limit; the application did not cause a Python syntax error.

## What changed?
- For a valid Retry-After delay of at most 30 seconds, the client waits for the provider
  delay plus a 0.5-second buffer, then retries the same failed create call once.
- This is at most one retry across an entire answer, not once per review/planning stage.
  If review is the call that fails, the draft stays internal and the review is retried,
  not the entire answer generation.
- Stop/cancel is honored by the existing premium workspace during the wait.
- Unknown delay or long-delay limits still return the safe cooldown/error; no model or key rotation.
- No retry once a streaming response has started. A failed review never publishes its draft.
- Pasting the current rate-limit error back into chat is now recognized as an error, not
  as a legal question, so it does not consume additional chat completions.
- Legal validation, retrieval, corpus, UI, settings, and voice workflows remain unchanged.
- No new runtime packages are required.

## Quick update to the existing project
Stop Streamlit with Control+C. Extract the ZIP, then replace the existing api_budget.py
with the updated file. The other functional source files are unchanged. You can also
run the complete new folder. Copy your existing .env privately if required; do not
share or commit API keys.

From the existing project directory in your Mac terminal:
```bash
source .venv/bin/activate
python -m streamlit run app.py
```
If your virtual environment has a different name, activate that one instead.

For a fresh installation, extract this ZIP and open its Vakeel_AI_Rate_Limit_Fix folder:
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open http://localhost:8501. Enter your Groq key in Settings (or configure it in .env).
Recommended settings for lower API usage: AI response mode Fast, retrieval engine
Fast (BM25), relevant passages 3. Advanced mode remains available.

## Expected result
On an initial temporary 20-second rate limit, the application shows
"Rate limit · retrying once in 20s…" and waits. If the provider permits the retry,
the normal answer workflow continues. If the retry fails, or quota is exhausted,
the app shows the rate-limit message and respects the cooldown.

The patch does not increase quota, guarantee availability, or bypass provider limits.
A daily quota must reset; check https://console.groq.com/settings/limits.
A regular Fast generated answer still normally requires draft + review calls.
Supported basic statutory definitions can still be answered locally without Groq.

## Test
```bash
PYTHONPATH=. python tests/test_retry_20_seconds.py -v
PYTHONPATH=. python -m unittest discover -s tests -v
```
The new tests use a fake provider and clock so they do not consume quota or actually
sleep. Actual provider quota and the user's API account were not accessed.
