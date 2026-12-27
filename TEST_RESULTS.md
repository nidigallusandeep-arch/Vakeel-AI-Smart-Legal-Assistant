# Source-backed definition release
- Python: **98/98 tests passed** (real bundled corpus; provider responses simulated).
- JavaScript: **4/4 regression scripts passed** (simulated browser bridge and voice behavior).
- All eight supported source definitions were retrieved from the actual corpus. The BNS answer uses the opening-purpose statement and a source citation to PDF page 1.
- English, Telugu, Hindi and English + Telugu output verified.
- Negative tests exclude wrong source IDs, missing purpose phrases, private documents, incorrect years, detailed/personal queries and wrong source mode.
- Workspace integration: exact BNS definition works without a key and during a simulated quota cooldown; zero provider constructors/calls. General and detailed questions remain on the existing checked model path.
- Existing tests for hosted generation/review, withholding unsafe drafts, rate-limit handling, caching, jurisdiction filters, legal retrieval, private document selection, and Streamlit navigation passed.
- No live Groq calls, real microphone/speaker, semantic model download or cloud deployment verified. Automated tests do not constitute legal certification.
