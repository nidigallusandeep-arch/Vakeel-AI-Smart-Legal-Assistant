# Vakeel AI — Validated RAG update

## What is new

The employment wage/termination route now runs a bounded LangGraph review of the draft using the retrieved sources. A draft is withheld while being reviewed. If the review rejects it, it can be revised once and reviewed again. If the review fails or a safe answer cannot be produced, the app returns a clear limitation. Other topics retain their existing streaming behavior. The existing chat interface, speech implementation and knowledge-base archive are preserved.

The review combines targeted checks for known errors and an LLM review that receives the retrieved passages. Checks include unsupported interest claims, automatic worker eligibility, exceptions to wage-claim timing, incorrect complaint sequencing, off-topic banking information, and citation validity. The labour reference notes include worker status and conciliation distinctions.

This is an additional safety layer, not a guarantee of legal correctness or independent lawyer review. It currently applies only to identified wage and termination questions. Rule checks target common English formulations; the model review may also assess other languages. The model reviewer is not an independent source of law. Review adds latency, provider calls (at most three additional calls), and possible cost/rate-limit impact. No additional API key is required. A stop request cannot immediately cancel an already executing provider call.

## Run the complete project on your Mac

Extract the ZIP into Downloads. In Terminal:

```bash
cd ~/Downloads/Vakeel_AI_Validated_RAG
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
PYTHONPATH=. python -m unittest discover -s tests -v
python -m streamlit run app.py
```

Configure GROQ_API_KEY using the existing application settings or `.env` (copy `.env.example` and supply your own key privately). Do not commit `.env` or `.streamlit/secrets.toml`.

## Update the existing Git repository after testing

The full project is based on the previous Legal Accuracy Update, itself based on main commit `b0f91e9`. If you have made further changes, inspect and merge the differences instead of overwriting them. This procedure assumes a clean, compatible repository in `~/Downloads/Vakeel_AI_Final`. Do not copy files into the update folder itself.

```bash
cd ~/Downloads/Vakeel_AI_Final
git status
git pull --rebase origin main
U=~/Downloads/Vakeel_AI_Validated_RAG
cp "$U/answer_review.py" "$U/labour_updates.py" "$U/legal_updates.py" "$U/rag_core.py" "$U/workspace.py" "$U/native_app.py" "$U/requirements.txt" "$U/LEGAL_ACCURACY_UPDATE.md" "$U/VALIDATED_RAG_UPDATE.md" .
cp "$U/cloud_ui/bridge.js" cloud_ui/
cp "$U/tests/test_answer_review.py" "$U/tests/test_labour_accuracy.py" "$U/tests/test_workspace.py" tests/
source .venv/bin/activate
python -m pip install -r requirements.txt
PYTHONPATH=. python -m unittest discover -s tests -v
git diff --stat
git add answer_review.py labour_updates.py legal_updates.py rag_core.py workspace.py native_app.py requirements.txt LEGAL_ACCURACY_UPDATE.md VALIDATED_RAG_UPDATE.md cloud_ui/bridge.js tests/test_answer_review.py tests/test_labour_accuracy.py tests/test_workspace.py
git diff --cached --stat
git commit -m "Add bounded legal answer review and validation"
git pull --rebase origin main
git push origin main
```

Resolve any pull conflicts before pushing. Do not force push. If deployed on Streamlit Community Cloud, check the deployment logs and restart the app if required after pushing.

## Tests performed

- 43 Python tests passed (including 11 new review-graph tests), using Python 3.12 and LangGraph 1.3.6.
- 4 JavaScript test scripts passed, including simulated voice behavior.
- Python/JavaScript syntax checks passed.
- Provider calls in automated tests were simulated. A real Groq response, physical microphone/speaker output, and deployed Streamlit Cloud behavior must still be tested by the user.

Suggested live test: `I worked as a software engineer for three years in Hyderabad. My employer terminated me without notice and owes two months of salary. Am I automatically eligible for retrenchment compensation? Explain the conditions and source each claim.`

Expected behavior: Do not infer worker status solely from tenure or title. Separate potential unpaid-wage and termination remedies. Cite applicable passages, identify missing facts, and avoid unrelated banking advice or promises of compensation. If adequate sources or a valid review are unavailable, report the limitation rather than presenting an unchecked draft.
