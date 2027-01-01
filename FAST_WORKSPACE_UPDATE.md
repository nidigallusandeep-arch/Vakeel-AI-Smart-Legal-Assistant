# Vakeel AI Fast — performance release

This is a complete update of the existing Gemini workspace, not a new empty project. The main entry point is `app.py`. See START_HERE.md for Mac setup.

## New behavior

| Question type | Fast Chat workflow | API requests |
|---|---|---|
| Greeting | Local language-specific greeting | 0 |
| Selected exact statutory definitions and overviews | Exact matching public text → source-backed answer | 0 |
| Exact ordinary educational questions (e.g. "What is Python?") | One streaming Gemini generation → basic local checks → labeled general information | normally 1 |
| Other legal, ambiguous, document or multi-part questions | Retrieval → streaming draft internally → legal evidence review → if needed one revision and re-review | depends on outcome |
| Research | Hosted planning → expanded retrieval → generation → reviewed report | depends on outcome |

The Article 21A answer uses the operative text on actual PDF page 42 of the bundled Constitution snapshot. It doesn't use a heading alone or decide an individual's eligibility. The local path is disabled for Advanced, detailed, private-document and dependent follow-up questions, as before.

## Gemini latency

The default text model is `gemini-3.8-flash`, using low thinking. This is a configurable model: access and quota depend on your Google AI Studio project. Existing saved settings may still specify another model, so explicitly change Model ID in Settings if necessary.

Fast mode uses:
- up to 8-second connect timeout;
- at most 32-second inactive generation reads and 20-second inactive review reads;
- a 50-second best-effort provider-work deadline, checked before each new request and between stream events (not a strict end-to-end guarantee when network reads or local retrieval block);
- at most one short retry for a provider-reported delay of five seconds or less, if enabled. Longer waits show the provider error rather than repeatedly spending requests.
Research uses more generous per-request timeouts and the existing bounded retry logic.

No automatic provider or key rotation. No claim of unlimited usage. Legal drafts are NOT streamed as verified answers before the existing evidence review. When review is unavailable, source-backed reference excerpts may be shown, separately labeled. The new fast-general optimization is narrowly limited to exact nonlegal educational questions, with a local check for legal content and invented citations. Basic local checks are not an independent assessment of factual correctness. A generator returning legal content routes back to review.

## Interface

A distinct Vakeel-branded conversation workspace: warm paper / forest tones, aligned reading column, compact responsive composer, Chat and Research, dark/light themes, history/search, copy/regenerate/edit/stop, PDF uploads, sources, export, Activity, and the existing hands-free voice chat. Real provider text is streamed for clearly general questions; legal workflow steps show actual status and measured times until the checked answer appears. An unchanged stream preview is not re-rendered on every status update. Activity now reports measured time to first provider text (absent for zero-request local answers).

No speech model, legal knowledge base or third-party provider can guarantee correct answers to every question. High-stakes or current legal questions require up-to-date official sources and professional advice. The dataset remains a snapshot. No live provider key, hardware microphone, actual sound playback or end-to-end provider speed was tested as part of this release. No cloud or Git changes were made.
