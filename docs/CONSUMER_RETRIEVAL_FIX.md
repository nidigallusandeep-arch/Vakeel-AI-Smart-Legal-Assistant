# Vakeel AI — consumer question retrieval fix

## Reported behavior
The app discarded a generated response after its legal-claim review.
The exact prior question tested was:
"What are my rights if an online seller refuses to refund a damaged product?"

The original Fast local query planner had no focused alias for this question,
and a local retrieval test returned zero passages. This is a reproducible
retrieval defect, not proof of the exact reason the user's live reviewer
rejected the draft. The live provider response was not available.

## Changes
- A narrow local search route recognizes consumer product-defect and remedy
  questions, including ordinary phrasing about refunds and replacements.
- Prioritize original public corpus excerpts from the Consumer Protection Act
  with complete, condition-bearing clauses. Preserve the original page,
  source ID, document title and source URL. The source text is joined from
  its overlapping chunks only when the overlap and both clause boundaries
  can be validated. No legal content is generated in retrieval.
- Keep the legal review active. Give the draft a focused instruction to
  distinguish conditional remedies from guarantees and not invent
  filing procedures or other specifics.
- If review still withholds a draft, the UI can display relevant original
  excerpts with the reference-only warning; never expose rejected draft prose.
- Private-only retrieval is not replaced by public references. Existing
  banking, labour and tenancy specialist routing remains in place.
- Earlier 429 fix (one automatic retry for provider delays up to 30 seconds)
  remains intact.

## Verify and run
Extract this ZIP, open Vakeel_AI_Retrieval_Fix in Terminal and run:
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
PYTHONPATH=. python tests/test_consumer_purchase.py -v
python -m streamlit run app.py
```
In an existing project, stop Streamlit, replace evidence_focus.py,
question_router.py, rag_core.py and reference_fallback.py, then restart.
Retain the updated api_budget.py from the previous 429 fix.
No new dependencies are required. Configure your API key privately.

Test the exact reported question using Fast mode and three passages.
The updated local retrieval returns PDF pages 21, 10 and 3 of the
bundled Consumer Protection Act, and all three fit the Fast context budget.
The final generated response still depends on available provider quota and
the evidence/review result. The corpus is a dated snapshot; this change
does not certify the law or guarantee that a particular remedy applies.
