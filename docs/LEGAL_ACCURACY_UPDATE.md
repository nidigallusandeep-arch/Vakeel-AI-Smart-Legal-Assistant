# Vakeel AI — legal accuracy upgrade

Based on the public GitHub main snapshot at commit `b0f91e9` (Improve legal RAG retrieval and effective date validation). This update retains the existing Streamlit component, UI, voice features, dataset, requirements, notebook and banking reference summaries. It is not a replacement repository and has not been pushed.

## What changed

- Official-source labour references: Code on Wages (minimum wage, wage payment, claims), Industrial Relations Code (retrenchment and commencement), 2026 IR amendment and SAMADHAN complaint guidance.
- Topic-scoped specialist rules. The previous always-on banking instructions have been split from universal temporal rules. Employment questions receive employment-specific guidance; banking questions keep their banking path.
- Existing hybrid retrieval retained, with topic-aware candidate filtering and prioritization. Private PDF indexes stay separate; public records are not injected into private-only retrieval.
- Current-question/follow-up isolation. A known dependent complaint/document question may use the last explicit topic; new explicit questions do not use unrelated previous topics.
- The actual question date remains separate from event dates. ISO-form dates in the question are labelled as mentioned dates, without assuming which event they describe, and checked against dated summaries. The model is instructed to ask clarifying questions when needed.
- Final citation normalization for [S1], [[S1]], and 【S1】; unavailable IDs are removed.
- Narrow final-output safeguard for the reported OTP/banking leakage in unrelated wage or termination answers. It discards the generated answer with a retry message if the known banking phrases appear, rather than inventing a replacement.
- No change to the UI or voice implementation. The source snapshot contains existing voice controls; this upgrade concerns legal retrieval and answer correctness.

## Apply to your existing MacBook repository

Extract the ZIP under Downloads. Open Terminal:

```bash
cd ~/Downloads/Vakeel_AI_Final
git status
git pull --rebase origin main
```

If there are local changes to the files listed below, save/commit them or back them up first. Do not overwrite uncommitted work. The upgrade is based on b0f91e9; review the diff if the repository has moved.

```bash
U=~/Downloads/Vakeel_AI_Legal_Accuracy_Update
cp "$U/legal_updates.py" "$U/labour_updates.py" "$U/rag_core.py" "$U/workspace.py" "$U/native_app.py" "$U/LEGAL_ACCURACY_UPDATE.md" .
cp "$U/tests/test_labour_accuracy.py" "$U/tests/test_workspace.py" tests/
source .venv/bin/activate
python -m pip install -r requirements.txt
PYTHONPATH=. python -m unittest discover -s tests -v
python -m streamlit run app.py
```

Open http://localhost:8501 and ask the example below in a new conversation. Use Official reference collection or Both, default Top-k 6, fast retrieval or the existing optional hybrid mode. Stop Streamlit with Ctrl+C before committing.

```bash
git diff --stat
git add legal_updates.py labour_updates.py rag_core.py workspace.py native_app.py tests/test_labour_accuracy.py tests/test_workspace.py LEGAL_ACCURACY_UPDATE.md
git diff --cached --stat
git commit -m "Add verified labour references and isolate legal RAG topics"
git pull --rebase origin main
git push origin main
git status
```

Do not stage .env, secrets, private documents or backup files. No API key is included. If a Git conflict occurs, resolve it consciously; do not force-push.

## Exact regression question

> My employer has not paid my salary for the last three months and terminated me without notice. What are my legal rights under Indian labour laws, where can I file a complaint, and what documents are required to claim my unpaid salary?

The real corpus retrieval test returns sections 17 and 45 of the Code on Wages, section 70 of the Industrial Relations Code, the 2026 transitional amendment, complaint preparation and commencement material. It excludes banking reference records and banking prompts for that question.

Test follow-ups: "Where can I file a complaint?" and "What documents are required?"
Then ask a new question such as "What is BNS?" or a banking fraud question; the old salary question must not contaminate the new subject.

## Verified reference URLs included in code

- [Code on Wages, 2019](https://www.indiacode.nic.in/bitstream/123456789/15793/1/aA2019-29.pdf) — sections 5–8, 16–17, 45.
- [Wage Code commencement notification S.O. 5322(E)](https://www.labour.gov.in/static/uploads/2025/12/0fd090d29a4576739079a7b565c8ca9d.pdf).
- [Industrial Relations Code, 2020](https://www.indiacode.nic.in/bitstream/123456789/22040/1/a35_of_2020.pdf) — sections 70, 79.
- [IR Code commencement notification S.O. 5320(E)](https://www.labour.gov.in/static/uploads/2025/12/3db01976470a13d7b54b0e6e410d42b8.pdf).
- [Industrial Relations Code (Amendment) Act, 2026](https://www.labour.gov.in/static/uploads/2026/02/91ef39e2096112f8b798e6c45c732e2f.pdf).
- [SAMADHAN state portal](https://apps.labour.gov.in/state-samadhan/).

The reference notes are paraphrases reviewed for the selected provisions, not a live legal-update feed or comprehensive coverage of all employment legislation and state rules. Specific wage rates, tribunals, statutory deadlines in other laws, exemptions, employment category, jurisdiction and later changes need individual checking. The original banking records have been preserved, not independently re-audited in this update.

## Tests executed

- 32 Python tests passed: original regression suite, 12 new labour-route tests, one new mocked end-to-end workspace guard test. Tests include real corpus retrieval, wrong-topic simulated semantic candidates, multilingual wage queries, private-only isolation, dates, banking preservation, citation normalization, and guard behavior.
- Four existing JavaScript test suites passed (simulated bridge, microphone detector, speech loop and voice quality); JavaScript and Python syntax checks passed.
- Live Groq or Azure API output, actual audio, optional downloaded FAISS embedding model, remote cloud behavior, legal entailment of arbitrary generated claims and new legal developments have not been validated. The final guard is not a general-purpose hallucination or legal accuracy verifier. It operates at completion; interim streaming tokens could still contain mistakes. The model can still make errors; verify legal information before relying on it.
