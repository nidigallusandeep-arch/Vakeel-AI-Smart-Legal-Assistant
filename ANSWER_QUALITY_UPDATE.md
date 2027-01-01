# Vakeel AI — Answer quality and reference fallback

This is the full optimized project with improved failure handling, not a new backend. It is based on Vakeel_AI_Optimized. No live Groq key or actual user logs were available, so the exact reason for the user's reported failed review cannot be determined from the message alone.

## What changed

- Review results distinguish truncated completion budget, invalid structured review, unavailable review/revision, unsupported claims, and missing evidence. Rate limits and authentication/model-not-found errors still surface separately rather than publishing a draft.
- Compact Fast-mode draft and review prompts reduce unnecessarily long responses and JSON. The review still checks legal and source claims; the same bounded revision and rate-limit policies remain.
- For exact named-statute definition questions, retrieval can prioritize the introductory passage in the corresponding actual public document, rather than just pages mentioning the statute. An explicitly different year is not treated as the named statute for this shortcut.
- If the AI draft is withheld, never publish rejected generated statements. Where retrieved passages exist, show them in a separately labeled reference-only panel, not as citations proving a verified answer. For exact statute-name lookups, optionally quote the document’s own introductory purpose (original-language text, whitespace normalized). This is extractive, not an invented legal interpretation. No new provider call is made for the fallback.
- The fallback is not cached as a validated answer. Unsupported facts, missing evidence, rate limits and reviewer errors can still prevent an AI-generated legal conclusion.
- Existing private-document isolation and consent, Fast/Advanced modes, voice code and legal corpus are preserved.

## Run

Extract into Downloads:

```bash
cd ~/Downloads/Vakeel_AI_Answer_Quality
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
PYTHONPATH=. python -m unittest discover -s tests -v
python -m streamlit run app.py
```

Set Groq key in Settings or local .env. Do not put the key into GitHub or send it in chat. Test `What is BNS?`, `What is the Consumer Protection Act?`, and a complex legal scenario. If the response is reference-only, read the reason; use Advanced mode or narrow the question if the quota permits. References are a limited, dated snapshot and are not automatically applicable to a real dispute. The original English source quote can remain English even when another response language is chosen.

## Git migration

If you already installed the previous optimized release in your actual Git repository, copy only these latest files after testing. Review local/remote changes first. If your repository is older, follow API_OPTIMIZATION.md for preceding files, using the new extracted folder as the source, and then apply this list. Do not copy a .venv, .env or secret.

```bash
cd ~/Downloads/Vakeel_AI_Final
git status
git pull --rebase origin main
U=~/Downloads/Vakeel_AI_Answer_Quality
cp "$U/reference_fallback.py" "$U/question_router.py" "$U/answer_review.py" "$U/rag_core.py" "$U/workspace.py" "$U/native_app.py" "$U/ANSWER_QUALITY_UPDATE.md" "$U/README.md" "$U/TEST_RESULTS.md" .
cp "$U/cloud_ui/app.js" cloud_ui/
cp "$U/tests/test_reference_fallback.py" "$U/tests/test_workspace.py" tests/
source .venv/bin/activate
python -m pip install -r requirements.txt
PYTHONPATH=. python -m unittest discover -s tests -v
git diff --stat
git add reference_fallback.py question_router.py answer_review.py rag_core.py workspace.py native_app.py ANSWER_QUALITY_UPDATE.md README.md TEST_RESULTS.md cloud_ui/app.js tests/test_reference_fallback.py tests/test_workspace.py
git diff --cached --stat
git commit -m "Improve legal answer review and reference fallback"
git pull --rebase origin main
git push origin main
```

Do not force push. Resolve merge conflicts before pushing. This bundle is not automatically deployed to your GitHub or Streamlit URL.

## Test results and limitations

79 Python tests passed, including eight new fallback tests with actual bundled-corpus reference extraction and simulated LLM outputs. Four prior JavaScript test scripts passed. Syntax checks passed. Live Groq answer generation, production browser UI, audio playback and cloud deployment remain to be tested. Automated validation does not certify legal accuracy; legal excerpts may be incomplete or not relevant to an individual dispute. This change improves the information returned after a rejected draft rather than guaranteeing a generated answer for every question.
