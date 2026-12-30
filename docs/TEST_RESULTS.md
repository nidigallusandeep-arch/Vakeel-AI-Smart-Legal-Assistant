# Source-backed definition release
- Python: **98/98 tests passed** (real bundled corpus; provider responses simulated).
- JavaScript: **4/4 regression scripts passed** (simulated browser bridge and voice behavior).
- All eight supported source definitions were retrieved from the actual corpus. The BNS answer uses the opening-purpose statement and a source citation to PDF page 1.
- English, Telugu, Hindi and English + Telugu output verified.
- Negative tests exclude wrong source IDs, missing purpose phrases, private documents, incorrect years, detailed/personal queries and wrong source mode.
- Workspace integration: exact BNS definition works without a key and during a simulated quota cooldown; zero provider constructors/calls. General and detailed questions remain on the existing checked model path.
- Existing tests for hosted generation/review, withholding unsafe drafts, rate-limit handling, caching, jurisdiction filters, legal retrieval, private document selection, and Streamlit navigation passed.
- No live Groq calls, real microphone/speaker, semantic model download or cloud deployment verified. Automated tests do not constitute legal certification.

# Rate-limit fix — 30 December 2026
- Full regression run: 110/110 Python tests passed, including seven new standalone retry tests.
- Additional targeted run: 14/14 API-budget tests passed, including two new workspace integration tests added after the full suite started (112 distinct Python tests passed across the two runs).
- 4/4 JavaScript regression scripts passed.
- Python syntax compilation passed.
- Temporary 20-second and 30-second limits, one total retry, no retry of long/unknown waits,
  cancellation, no post-stream replay, and pasted error detection are covered.
- Workspace integration verified that a 20-second review failure retries the review without
  drafting the answer again.
- No actual Groq requests were sent, and no quota/account status or live deployment was verified.

# Consumer purchase retrieval fix
- 117/117 Python tests passed in the full regression suite, including the five new real-corpus consumer purchase tests.
- 4/4 JavaScript regression scripts passed.
- Exact prior natural-language question: now retrieves three passages from the bundled public source (PDF pp. 21, 10, 3), all within the Fast context cap.
- The normalized text of all three excerpts was verified as an exact substring of the corresponding original bundled page.
- Verified source-only fallback and no private-source misclassification in new tests.
- No live Groq credentials, live generated responses, cloud deployment, or independently current legal sources tested.
