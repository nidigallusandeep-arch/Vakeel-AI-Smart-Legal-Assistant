# Jurisdiction-aware retrieval and answer fallback
Reference review date: 26 December 2026 (IST).

## Reproduced issue
The previous actual bundled index retrieved zero evidence passages for the long Telangana landlord/security-deposit question in Fast mode. A shorter query could retrieve the Andhra Pradesh Residential and Non-Residential Premises Tenancy Act, 2017, which is not authority for a Telangana dispute. The exact live reviewer request was not available, so this is a demonstrated retrieval problem, not a diagnosis of every possible reviewer rejection.

## Changes
- Short, focused search aliases and a rental-deposit intent route (including English, Telugu and Hindi phrases).
- Add three official-source reference summaries in tenancy_updates.py. Original documents:
  - https://www.indiacode.nic.in/indiacode/handle/123456789/8607?view_type=browse
  - https://www.indiacode.nic.in/bitstream/123456789/8607/1/act_15_of_1960.pdf (sections 7, 8, 26, 32)
  - https://www.indiacode.nic.in/bitstream/123456789/2187/2/A187209.pdf (sections 37 and 73)
  - https://tslsa.telangana.gov.in/faqs.php
  - https://tslsa.telangana.gov.in/legal-services.php
- Original-question state filtering for the known AP and Telangana tenancy records; missing state does not imply Telangana. No universal state-law coverage.
- Conditional explanations of rent-control applicability and contractual claims. No automatic full refund, court choice or blanket one-month deposit cap; source page 0 means a summary, not an original PDF page.
- High-level practical evidence suggestions and clearly marked reference-only notes if review cannot substantiate a draft. The rejected generated text remains hidden. These notes are not an independently verified legal determination.
- Existing review/revision limits, Groq rate-limit handling, private-document isolation, speech features and frontend are preserved.

## Run on a Mac
Extract the complete archive to Downloads. Then:
```bash
cd ~/Downloads/Vakeel_AI_Jurisdiction_Update
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
Enter your own Groq API key in Settings, or configure it in an untracked local .env/secrets file using the supplied examples. Never publish a real API key. If deploying to Streamlit Cloud, select app.py and configure secrets in the cloud dashboard. No live/cloud service has been changed by this archive.

## Test
```bash
PYTHONPATH=. python -m unittest discover -s tests -v
```
Ask:
> My landlord is refusing to return my ₹50,000 security deposit even though I have vacated the house and paid all pending rent. What are my legal rights, what documents should I collect, and what legal remedies may be available in Telangana?

Fast mode with the official source collection and top-k 3 returns all three new notes within the 5,700-character evidence budget. Advanced can use query planning; it does not bypass state filtering. If the reviewer rejects the draft again, the reference-only answer should show labeled notes rather than the failed draft. An actual model answer may differ. This does not establish that a tenant qualifies for any particular remedy.

## Git update
Use the extracted folder for local testing first. For an existing clone, compare the updated files to its current main branch before replacing them. This release changes tenancy_updates.py, question_router.py, rag_core.py, answer_review.py, reference_fallback.py, tests/test_tenancy_jurisdiction.py, README.md, TEST_RESULTS.md, and this document relative to Answer Quality. If your repository is an earlier version, merge the previous updates too; don't overwrite unrelated commits. Never stage your .env, secrets.toml or virtual environment.

## Limitations
Only the reference sources listed above were checked for this update. A finite local corpus cannot reliably answer every Indian legal question. Laws, amendments, local practice and case facts require further verification. No live Groq calls, real audio device test, optional model download or deployment was performed; the automated provider and voice tests use simulations. The shared index holds public records only. Uploaded documents remain session-private and do not establish public law.
