# Gemini + voice + research update

## Architecture

User → workspace mode → question routing → source retrieval → Gemini streamed draft → LangGraph review → accept, revise once, or reference-only fallback → text answer → optional neural speech.

General questions not requiring legal evidence can show an explicitly unreviewed live preview. Legal drafts remain hidden until review; the UI reports real generation/review stages. Research mode requests a structured report, not hidden reasoning, and does not automatically execute external tasks. Local statutory definitions and exact greetings can answer without provider calls.

## Implementation files

- gemini_core.py: stateless Gemini Interactions REST adapter (API revision 2026-05-20), text streaming, structured planner/review output, multilingual speech transcription and WAV generation. Removes thought events, checks terminal status, bounds input sizes, validates audio, preserves sanitized 429 retry hints, and closes the HTTP stream.
- workspace.py: explicit Gemini or Groq selection, provider-specific credentials, budget and activity, local greetings, user-selected Research report prompt. Separate consents for private PDF text and hosted audio. No automatic cross-provider transfer.
- cloud_ui/: original Vakeel workspace with two modes, provider indicator and settings, hosted Gemini voice, device fallback, automatic resumption, and compact composer.
- tests/test_gemini.py: mock-transport protocol tests and workspace integration. Frontend tests exercise mocked browser functions, not real hardware.

## Provider access

The models in .env.example are documented Gemini model IDs selected for this build. Access, TTS billing and quotas depend on your Google project. This app does not promise unlimited usage, all questions answered, or guaranteed legal accuracy. The Gemini request uses store=false for stateless interactions; Google may still process and retain data according to its terms. Do not submit confidential information unless authorized and comfortable with provider handling. The optional Groq backend and Azure/device speech remain selectable.

Docs:
- https://aistudio.google.com/docs/models/gemini-helium
- https://aistudio.google.com/docs/text-generation
- https://aistudio.google.com/docs/speech-generation
- https://aistudio.google.com/docs/audio
- https://aistudio.google.com/docs/interactions-overview

## Verification

118 existing Python regression tests and 7 new Gemini tests passed using mock providers and HTTP transports. Six JavaScript simulation suites passed. Real Gemini requests, microphone permission, voice quality, and live browser rendering require a test with your own authorized key and browser. Gemini may also return 429; wait or change your plan through the provider. Do not use key rotation to evade quotas. Past notebook and native fallback are not migrated.
