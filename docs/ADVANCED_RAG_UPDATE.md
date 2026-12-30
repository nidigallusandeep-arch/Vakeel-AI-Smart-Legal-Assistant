# Vakeel AI — Advanced all-topic RAG

This complete project builds on the previous Validated RAG update, with the existing Streamlit component, public corpus, Groq settings, voice implementations and optional semantic retrieval preserved.

## New backend
1. Understand the current question: a bounded Groq JSON planner identifies legal/general/unclear intent and generates up to three English search rewrites. The original question remains a retrieval candidate. Local phrase matching and aliases are used if planning fails. No retrieved document text or assistant history is sent to the planner.
2. Retrieve evidence: search up to five bounded queries, combine retrieval results, preserve specialist labour/banking routing, and prioritize numbered headings in an explicitly named statute. Optional multilingual FAISS search is retained. No external legal web search is added. The public dataset is unchanged.
3. For document summaries, sample pages from selected private PDFs. The output is an excerpt-based overview, not an exhaustive review. Consent is required before private document text is sent to the hosted model.
4. Generate one candidate answer using the selected language and response style. General non-legal questions can be answered from model knowledge when enabled. If legal support is incomplete, give carefully limited orientation and ask for missing facts, not invented sections, rights, deadlines or compensation.
5. Review all topics using LangGraph. The graph checks citation IDs, known labour errors, source grounding, current-question relevance, language, legal qualifications and unsupported claims. One revision is allowed and reviewed again. The reviewer is another call to the same model, not an independent authority. If it fails, the draft is withheld.
6. Publish only the reviewed answer and cited excerpts. The existing chat and voice UI is retained. Live progress is visible but raw tokens are deliberately hidden until review finishes.

## MacBook setup

Extract this ZIP to Downloads and use the extracted folder, not your older Git repository.

```bash
cd ~/Downloads/Vakeel_AI_Advanced_RAG
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
PYTHONPATH=. python -m unittest discover -s tests -v
python -m streamlit run app.py
```

Add your own Groq API key in Settings, or set GROQ_API_KEY in a local .env file copied from .env.example. Do not paste a key into the terminal as a command or commit the key. Choose "Answer beyond the knowledge base" in Settings to enable general questions. In strict mode the assistant returns a limitation when supporting material is unavailable. Optional semantic search: `python -m pip install -r requirements-semantic.txt` (downloads a multilingual embedding model on first use; may consume substantial RAM).

The premium app entry is app.py; the retained native_app.py is an alternate Streamlit interface. The original Jupyter notebook is retained as historical material and is not the updated application entry point.

## Update your existing GitHub repository

The new bundle was built from the previously delivered Vakeel_AI_Validated_RAG source, originally based on main commit b0f91e9. It has not been pushed to GitHub. First test locally. After stopping the app, go back to your existing repository. Review local/remote changes before replacing files, especially if the repo has changed since the earlier updates. With a compatible, clean repository:

```bash
cd ~/Downloads/Vakeel_AI_Final
git status
git pull --rebase origin main
U=~/Downloads/Vakeel_AI_Advanced_RAG
cp "$U/question_router.py" "$U/answer_review.py" "$U/rag_core.py" "$U/legal_updates.py" "$U/labour_updates.py" "$U/workspace.py" "$U/native_app.py" "$U/requirements.txt" "$U/ADVANCED_RAG_UPDATE.md" "$U/README.md" "$U/TEST_RESULTS.md" .
cp "$U/cloud_ui/app.js" "$U/cloud_ui/bridge.js" cloud_ui/
cp "$U/tests/test_advanced_rag.py" "$U/tests/test_answer_review.py" "$U/tests/test_general.py" "$U/tests/test_ui.py" "$U/tests/test_workspace.py" "$U/tests/test_labour_accuracy.py" tests/
source .venv/bin/activate
python -m pip install -r requirements.txt
PYTHONPATH=. python -m unittest discover -s tests -v
git diff --stat
git add question_router.py answer_review.py rag_core.py legal_updates.py labour_updates.py workspace.py native_app.py requirements.txt ADVANCED_RAG_UPDATE.md README.md TEST_RESULTS.md cloud_ui/app.js cloud_ui/bridge.js tests/test_advanced_rag.py tests/test_answer_review.py tests/test_general.py tests/test_ui.py tests/test_workspace.py tests/test_labour_accuracy.py
git diff --cached --stat
git commit -m "Upgrade Vakeel AI to advanced multilingual validated RAG"
git pull --rebase origin main
git push origin main
```

Do not force push or commit .env, private PDFs, .venv or backup files. If you run into a merge conflict, inspect and resolve it before pushing. If you want to keep existing README edits, merge the relevant sections instead of replacing it.

## Example questions to test manually
- What is the difference between BNS and BNSS?
- Explain section 318 of BNS with its conditions.
- What are the legal protections against domestic violence?
- I bought a defective product and the seller refuses a refund. What information should I gather?
- My landlord in Telangana is not returning my security deposit. What depends on the rental agreement and state law?
- నా చెక్కు బౌన్స్ అయింది. ఇప్పుడు ఏం చేయాలి?
- Follow up: What documents are required?
- What is a Python list?
- Upload a PDF and ask: Summarize the uploaded document, identify important clauses, and tell me which pages support your explanation.
- In strict mode, ask a question not in the corpus: it should clearly report limited or missing evidence.

## Testing and limitations

59 Python tests and four JavaScript test scripts passed. Provider calls are simulated in tests; real corpus retrieval, numbered heading retrieval, graph execution, native UI smoke tests, private upload isolation and simulated voice/bridge logic are tested. No real Groq key or actual microphone/speaker was used. Live deployment and semantic model download were not tested.

The system cannot guarantee a correct answer to every legal or general question. The data is a limited source snapshot. The answer reviewer can miss claims, model errors, misleading citations or changes to law. English-based deterministic checks are not exhaustive. Retrieval and document summaries are bounded, not full corpus reading. Source-linked means citations were returned and reviewed, not independently verified as accurate/current legal advice. A human qualified advocate should review real disputes. The same hosted model performs planning/generation/review, so normal requests may use 3 provider calls and revision can raise the maximum to 5. Response times and costs may increase; stop requests are cooperative rather than immediately cancelling an in-flight provider call. Session-based history is not persistent cloud storage.
