# Vakeel AI — API optimized release

A complete, compatible update of Vakeel_AI_Advanced_RAG. The existing dataset, legal specialist routing, chat interface and voice implementation are preserved.

## What changed

| Feature | Fast (default) | Advanced |
|---|---|---|
| Query planning | Local rules and aliases | Hosted multilingual JSON planner |
| Normal generation and review calls | 2 | 3 |
| One permitted revision and re-review | Up to 4 total | Up to 5 total |
| Retrieved passages | Default 3, cap 4 | Settings allow up to 10 |
| Evidence budget (estimated characters incl. source metadata) | 5,700 | 10,000 |
| Draft completion token cap | 1,400 | 3,000 |
| Reviewer completion token cap | 1,200 | 2,200 |
| GPT-OSS reasoning effort | Low | Medium |

Actual usage depends on query, model, review and provider accounting. A short retry may add one provider attempt. These are maximum completion budgets, not guarantees of rate-limit avoidance. The normal fast-mode generation still goes through automated review, so an unsupported or failed review cannot expose the candidate draft. Shorter budget/less retrieval may reduce breadth; complex legal scenarios and translated or code-mixed queries can benefit from Advanced. The reviewer is not an independent source of law.

## HTTP 429 handling

- Detect provider rate-limit errors from planning, generation, review and revision.
- Read the sanitized Retry-After header if present. Retry once per question only when the provider's delay is at most 30 seconds (including a typical 20-second wait; a small buffer is added). Long delays and missing headers do not trigger automatic retries.
- Apply a session-local, credential-fingerprint/model cooldown. Unknown retry times apply a 15-second local cooldown, not a claim about the provider reset.
- A rate limit during a stream is not replayed. No automatic key rotation or silent model switch.
- If review is rate-limited, withhold the unreviewed candidate and show a separate error.
- The chat displays Retry rather than a normal answer action for failed responses. Exact pasted known UI rate-limit messages are intercepted locally, not sent to the LLM.
- This is not a distributed/global quota manager. Shared Streamlit Cloud users can still exhaust the same provider organization's quota. The limits page remains authoritative: https://console.groq.com/settings/limits
- The separate speech services retain their original audio-specific behavior and limits.

## Cache

The premium workspace and alternate native interface keep a short-lived cache in the current Streamlit session, not global storage. It is restricted to exact generic public legal-definition questions with successfully reviewed source-linked answers. No private documents, personal disputes, follow-ups, credentials, failed reviews or general answers are cached. TTL is ten minutes, maximum 24 entries. Cache varies by model/credential fingerprint, language, style, mode, passage setting, general-answer setting and voice setting. The premium Regenerate action bypasses the cache. Cached answers are labeled; verify legal information independently.

## Run on MacBook

Extract ZIP in Downloads. Use this directory, not an older unpacked update:

```bash
cd ~/Downloads/Vakeel_AI_Optimized
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
PYTHONPATH=. python -m unittest discover -s tests -v
python -m streamlit run app.py
```

Open http://localhost:8501. Configure the existing Groq API key privately in Settings or .env. In Settings, AI response mode = Fast; Retrieval engine = Fast BM25; Relevant passages = 3. For a more complex legal question switch AI response mode to Advanced. If you previously got a 429, quota may still be exhausted; wait for its reset.

## Git upgrade after local testing

This release is based on your previously delivered Vakeel_AI_Advanced_RAG package (original repository baseline b0f91e9). It has not been pushed. If your actual repository has changed, compare and merge the changed files before overwriting. Use your existing Git directory with a clean working tree. Do not copy a virtual environment, .env or secrets file.

```bash
cd ~/Downloads/Vakeel_AI_Final
git status
git pull --rebase origin main
U=~/Downloads/Vakeel_AI_Optimized
cp "$U/api_budget.py" "$U/question_router.py" "$U/answer_review.py" "$U/rag_core.py" "$U/legal_updates.py" "$U/labour_updates.py" "$U/workspace.py" "$U/native_app.py" "$U/requirements.txt" "$U/API_OPTIMIZATION.md" "$U/ADVANCED_RAG_UPDATE.md" "$U/README.md" "$U/TEST_RESULTS.md" .
cp "$U/cloud_ui/app.js" "$U/cloud_ui/index.html" "$U/cloud_ui/bridge.js" cloud_ui/
cp "$U/tests/test_api_budget.py" "$U/tests/test_advanced_rag.py" "$U/tests/test_answer_review.py" "$U/tests/test_general.py" "$U/tests/test_ui.py" "$U/tests/test_workspace.py" "$U/tests/test_labour_accuracy.py" tests/
source .venv/bin/activate
python -m pip install -r requirements.txt
PYTHONPATH=. python -m unittest discover -s tests -v
git diff --stat
git add api_budget.py question_router.py answer_review.py rag_core.py legal_updates.py labour_updates.py workspace.py native_app.py requirements.txt API_OPTIMIZATION.md ADVANCED_RAG_UPDATE.md README.md TEST_RESULTS.md cloud_ui/app.js cloud_ui/index.html cloud_ui/bridge.js tests/test_api_budget.py tests/test_advanced_rag.py tests/test_answer_review.py tests/test_general.py tests/test_ui.py tests/test_workspace.py tests/test_labour_accuracy.py
git diff --cached --stat
git commit -m "Optimize Groq usage and handle rate limits"
git pull --rebase origin main
git push origin main
```

If you made changes in README or other files, merge them rather than blindly replacing them. Do not force push. Check Cloud deployment logs after pushing.

## Tests

In the earlier API optimization release, 71 Python tests (12 additional rate and cache tests) passed with simulated provider calls and actual public retrieval. Four original JavaScript scripts pass, including simulated voice/bridge behavior. New UI response-mode controls had syntax checks, and the alternate native Streamlit interface was smoke-tested in that earlier release. Actual provider quota behavior, live answers, deployed browser, physical speaker and microphone are not tested. The public corpus is a limited dated snapshot. No current-law guarantee.
