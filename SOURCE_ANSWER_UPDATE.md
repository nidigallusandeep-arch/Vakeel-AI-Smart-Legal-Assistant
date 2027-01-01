# Local source-backed definitions
## Problem
The user asked "What is BNS?" and the generated draft was discarded by the automated reviewer. The available fallback correctly found the BNS opening passage. The exact provider draft and review were not available; this update therefore removes the need for model generation for a narrow class of basic definitions rather than relaxing verification.

## Behavior
When the settings are Fast mode, Simple explanation, Official reference collection, and the current question is an exact named-statute definition, the answer is a brief paraphrase of the actual opening-purpose statement in the bundled source. A matching source title, public source identity, evidence phrase and HTTPS source link are required. Source page and citation are included. The answer is explicitly labeled a source-backed definition, not an individualized legal conclusion. No Groq call or API key is required for this route.

Supported sources: BNS, BNSS, BSA, Consumer Protection Act, RTI Act, Code on Wages, Industrial Relations Code and Digital Personal Data Protection Act. English, Telugu, Hindi and English + Telugu output provided (the alternative native UI offers English, Telugu and Hindi). The local route does not provide effective-date conclusions, specific statutory sections, case remedies, legal advice or private-document claims. Such requests, detailed responses and Advanced mode retain the previous review pipeline and rate limits. No universal legal coverage or model-review accuracy is promised.

## Run on Mac using previously installed environment
Extract this new ZIP into Downloads. If the previous Jurisdiction Update folder still exists, reuse its virtual environment while running the new project:
```bash
cd ~/Downloads/Vakeel_AI_Source_Answer_Update
source ~/Downloads/Vakeel_AI_Jurisdiction_Update/.venv/bin/activate
python -m streamlit run app.py
```
If that environment no longer exists, create a new .venv and install requirements.txt first. Complete local definitions require no key. For other questions configure a new, unexposed Groq API key in the new project's .env or the application's Settings. Never publish credentials. No deployment was changed.

Test by asking exactly "What is BNS?" using the three settings above. The response should include the act's title, explanation about criminal offences, [S1], and a Source-backed definition notice. Then ask a detailed legal question to use the regular hosted workflow. Live hosted calls, current statutory applicability, and real audio playback remain unverified by local tests.

## Test commands
```bash
PYTHONPATH=. python -m unittest discover -s tests -v
```
Use TEST_RESULTS.md for actual test results. Existing hosted-pipeline tests explicitly choose Detailed explanation so they continue exercising the reviewed model path rather than the new exact definition path.
