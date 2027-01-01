# Voice Fix update (Mac local mode)

**Recommended for local voice use:** run `python run_voice.py` and open http://127.0.0.1:8501. Stop any old Streamlit instance first. The local launcher serves the same interface directly, so microphone and media permissions no longer depend on a Streamlit iframe. Settings → **Automatic (local voice first)** → Test voice. The browser may require pressing Play on the visible audio control. Existing Streamlit deployment: keep using `app.py`. See [VOICE_FIX.md](VOICE_FIX.md) for troubleshooting and limitations.

# Vakeel AI — Fast Gemini Workspace

**Latest release:** Fast streaming, zero-request source definitions, narrowly scoped one-request educational answers, bounded Gemini waits, measured model response latency, and refined Vakeel UI. See [FAST_WORKSPACE_UPDATE.md](FAST_WORKSPACE_UPDATE.md). See [START_HERE.md](START_HERE.md) for exact setup and [GEMINI_UPDATE.md](GEMINI_UPDATE.md) for implementation details. Older release notes below describe historical Groq releases.

[START_HERE.md](START_HERE.md) — new conversation-first interface, installation and testing. The existing advanced RAG backend is preserved.

# Advanced workspace update

See [ADVANCED_WORKSPACE.md](ADVANCED_WORKSPACE.md) for installation, live activity, source/library inspector, conversation controls, quota handling and evaluation.

# Real-time update

See [REALTIME_UPDATE.md](REALTIME_UPDATE.md) for the new complete app, run instructions and limitations. The existing project documentation follows.


# Vakeel AI – Smart Legal Assistant Using RAG

## Source-backed definitions release (previous)

In Fast mode, Simple explanation, and Official references, eight common named-statute definitions are answered locally from validated opening-document records. These short source-backed explanations do not require Groq or automated model review, and remain available during provider quota limits. Detailed, personal, current-law, procedural and document questions still use the existing reviewed RAG workflow. See [SOURCE_ANSWER_UPDATE.md](SOURCE_ANSWER_UPDATE.md).

## Jurisdiction-aware RAG release (previous release)

Long rental-deposit questions now route to relevant national and state-specific evidence. Three added official-source summaries cover Telangana rent-control applicability, Indian contract obligations and conditional recovery, and Telangana legal-aid information. The original question—not a speculative AI rewrite—controls selection of Telangana/Andhra Pradesh references. If automated review fails, the interface can display labeled human-authored reference notes without exposing the rejected draft. See [JURISDICTION_UPDATE.md](JURISDICTION_UPDATE.md).

## Answer-quality and reference fallback release (previous release)

A failed or truncated automated review no longer hides all retrieved source material. The assistant distinguishes the reason, discards the unreviewed draft, and offers labeled reference excerpts for the selected knowledge base. Named statute definition searches prioritize actual opening text. Fast mode keeps the compact response budget and existing rate-limit protection. See [ANSWER_QUALITY_UPDATE.md](ANSWER_QUALITY_UPDATE.md).

## API-optimized release (previous release)

Fast is now the default AI response mode. It uses local query planning, a smaller evidence/completion budget and the same bounded answer review. Advanced retains hosted multilingual query rewriting and a larger evidence budget. See [API_OPTIMIZATION.md](API_OPTIMIZATION.md) for setup, rate-limit behavior, testing and Git migration. The live deployment has not been updated by this bundle.

## Advanced all-topic RAG update (previous release)

This complete source bundle includes multi-query planning, multilingual query rewriting, numbered statute passage matching, and a bounded LangGraph review for every question. The interface shows progress while the draft is generated and reviewed, then displays the approved answer. This intentionally replaces unreviewed token-by-token display.

See [ADVANCED_RAG_UPDATE.md](ADVANCED_RAG_UPDATE.md) for setup, Git migration, test results and limitations. The live link below is the existing deployment; this new code is not automatically deployed.

## Live Demo

[Launch Vakeel AI](https://vakeel-ai-smart-legal-assistant-d8wkxaqzgzsronkawzvlru.streamlit.app/)

## Project Overview

Vakeel AI is an AI-powered legal information assistant developed using Retrieval-Augmented Generation (RAG), Large Language Models (LLMs), and Natural Language Processing (NLP).

The application helps users understand Indian laws, legal rights, legal terminology, and legal documents through simple and interactive conversations.

It supports multilingual communication, document analysis, real-time AI responses, and hands-free voice conversations.

## Problem Statement

Many people in India face difficulties in understanding laws and legal documents because of complex legal language, limited awareness of legal rights, and difficulty accessing affordable legal guidance.

Vakeel AI aims to address these challenges by providing an accessible and user-friendly legal information platform.

## Project Objectives

- Simplify complex legal concepts.
- Improve awareness of Indian laws and legal rights.
- Provide context-aware legal information using RAG.
- Help users understand legal documents.
- Support multilingual text and voice conversations.
- Provide relevant legal source references.

## Key Features

### Intelligent Legal Chatbot

- Natural language question answering.
- Source-backed basic definitions and live generation/review progress for all generated answers.
- Context-aware legal explanations.
- General knowledge support.
- Follow-up question handling.

### Advanced RAG System

- Legal document retrieval.
- Multilingual query planning and multi-query BM25 retrieval.
- Named statute section/article heading prioritization.
- Bounded LangGraph validation and one revision attempt.
- Optional FAISS semantic search.
- Multilingual Hugging Face embeddings.
- Context-aware response generation.
- Source references and PDF page numbers.

### Real-Time Voice Assistant

- Voice greeting.
- Automatic speech recognition.
- Automatic question submission.
- AI-generated voice responses.
- Continuous hands-free conversation.
- Read aloud functionality.
- Adjustable speaking speed.
- Audio playback and speaker testing.
- Stop voice controls.

### Legal Document Analysis

- Multiple PDF uploads.
- Document question answering.
- Legal terminology explanation.
- Excerpt-based document overviews across uploaded PDFs (not exhaustive document review).
- Simplified legal information.

### Modern User Interface

- Premium responsive chatbot interface.
- Dark and light themes.
- Conversation history.
- Search conversations.
- Rename and delete conversations.
- Edit and regenerate messages.
- Copy responses.
- English, Telugu and Hindi support.

## Legal Knowledge Base

The project includes a structured legal dataset containing
34 bundled source documents and 4,239 extracted document pages, plus 15 previously curated banking and labour reference records. These are snapshots, not live legal updates.

| No. | Legal Category |
|---|---|
| 1 | Indian Constitution |
| 2 | Fundamental Rights and Duties |
| 3 | Bharatiya Nyaya Sanhita (BNS) |
| 4 | Bharatiya Nagarik Suraksha Sanhita (BNSS) |
| 5 | Bharatiya Sakshya Adhiniyam (BSA) |
| 6 | Consumer Protection Laws |
| 7 | Cyber Laws and Data Protection |
| 8 | Family and Marriage Laws |
| 9 | Women and Children Protection |
| 10 | Property and Rental Laws |
| 11 | Employment and Labour Laws |
| 12 | Contract and Commercial Laws |
| 13 | Right to Information |
| 14 | Legal Aid and Legal Procedures |
| 15 | Legal Terminology and Document Guides |

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Streamlit | Web application and deployment |
| RAG | Knowledge-based answer generation |
| Google Gemini Interactions API | Primary text generation, planning and review |
| Groq API | Optional LLM inference |
| Hugging Face | Multilingual embedding models |
| FAISS | Vector similarity search |
| BM25 | Keyword-based retrieval |
| Whisper | Speech-to-text conversion |
| Gemini TTS | Primary multilingual neural speech (requires access) |
| Groq TTS | Optional natural English speech |
| Azure Speech | Optional multilingual neural voices |
| Web Speech API | Device-based text-to-speech |
| PyPDF | PDF document processing |
| HTML | Frontend structure |
| CSS | Responsive UI design |
| JavaScript | Interactive chat and voice features |
| GitHub | Version control |
| Streamlit Cloud | Cloud deployment |

## System Architecture

```text
User Question (Text / Voice)
            |
            v
     Vakeel AI Interface
            |
            v
      Multilingual Query Planner
            |
            v
     Legal Knowledge Base
            |
            v
     BM25 + Optional Semantic Search
            |
            v
   Relevant Legal Information
            |
            v
       Context Generation
            |
            v
          Gemini / Groq LLM
            |
            v
    LangGraph Source/Quality Review
            |
            v
    Reviewed Response with Sources
            |
            v
      Text / Voice Output
```

## Voice Conversation Workflow

```text
User Speaks
     |
     v
Automatic Silence Detection
     |
     v
Whisper Speech-to-Text
     |
     v
RAG Knowledge Retrieval
     |
     v
Gemini / Groq LLM Response
     |
     v
Text-to-Speech
     |
     v
Audio Playback
     |
     v
Automatically Listen Again
```

## Official Legal Data Sources

- India Code
- Legislative Department, Government of India
- Ministry of Home Affairs
- Supreme Court of India
- National Legal Services Authority (NALSA)
- Gazette of India
- Ministry of Labour and Employment
- Ministry of Electronics and Information Technology

## Project Structure

```text
Vakeel_AI/
├── app.py
├── reference_fallback.py
├── api_budget.py
├── question_router.py
├── answer_review.py
├── rag_core.py
├── legal_updates.py
├── labour_updates.py
├── workspace.py
├── speech_core.py
├── native_app.py
├── cloud_ui/
├── data/
├── tests/
├── .streamlit/
├── .env.example
├── .gitignore
├── requirements.txt
├── requirements-semantic.txt
├── TEST_RESULTS.md
└── README.md
```

## Installation and Setup

### Clone the Repository

```bash
git clone https://github.com/nidigallusandeep-arch/Vakeel-AI-Smart-Legal-Assistant.git
```

### Navigate to the Project

```bash
cd Vakeel-AI-Smart-Legal-Assistant
```

### Create Virtual Environment

```bash
python3 -m venv myenv
```

### Activate Virtual Environment

```bash
source myenv/bin/activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Optional Semantic Search Dependencies

```bash
pip install -r requirements-semantic.txt
```

### Configure API Key

Create a `.env` file:

```env
GROQ_API_KEY=your_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

Never upload API keys or private legal documents to GitHub.

### Run the Application

```bash
python -m streamlit run app.py
```

## Example Questions

- What are fundamental rights in India?
- What is the difference between BNS and BNSS?
- What is the Consumer Protection Act?
- What are the legal protections against domestic violence?
- How can citizens access free legal aid?
- What is the Right to Information Act?
- Explain the clauses in my rental agreement.
- What are the legal remedies for unpaid salary?

## Applications

- Legal awareness and education.
- Legal document understanding.
- Consumer rights awareness.
- Legal terminology learning.
- Multilingual legal information assistance.
- Legal research support.

## Advantages

- Easy-to-understand legal explanations.
- Interactive text and voice conversations.
- Centralized legal knowledge base.
- Multilingual support.
- Relevant source references.
- Accessible web-based application.

## Limitations

- Legal information depends on the quality and currency
  of the knowledge base.
- Laws and regulations may change over time.
- Internet access is required for hosted AI services.
- API rate limits may affect response generation.
- Voice quality depends on browser and speech-provider support.
- AI-generated legal information requires verification.
- Live microphone and audio playback require device testing.

## Future Enhancements

- Independent legal expert review and maintained legal source updates.
- Advanced legal document analysis.
- OCR for scanned legal documents.
- Legal source and amendment verification.
- Advanced RAG reranking.
- Legal document drafting assistance.
- User authentication.
- Persistent conversation storage.
- RAG performance evaluation.
- Improved multilingual voice conversations.

## Deployment

The application is deployed using Streamlit Community Cloud.

[Access Vakeel AI](https://vakeel-ai-smart-legal-assistant-d8wkxaqzgzsronkawzvlru.streamlit.app/)

## Learning Outcomes

Through this project, I gained practical experience in:

- Generative AI
- Retrieval-Augmented Generation
- Large Language Models
- Natural Language Processing
- Prompt Engineering
- Vector Databases
- Hybrid Retrieval
- Speech-to-Text
- Text-to-Speech
- Frontend and Backend Development
- Cloud Deployment

## Legal Disclaimer

Vakeel AI is designed for educational and general legal
information purposes. It is not a substitute for professional
legal advice from a qualified advocate.

Users should verify important legal information against
current official sources and consult a qualified legal
professional when necessary.

## Author

Nidigallu Sandeep

Aspiring Data Scientist | Machine Learning | Generative AI

## Conclusion

Vakeel AI demonstrates how Generative AI, RAG, NLP and voice
technologies can be combined to make legal information
more accessible, interactive and understandable.

---

If you find this project useful, consider giving the
repository a star.


## Legal accuracy upgrade

See [LEGAL_ACCURACY_UPDATE.md](LEGAL_ACCURACY_UPDATE.md) for the historical targeted wage/termination RAG upgrade, installation, tests and limitations.

## Validated RAG update

See [VALIDATED_RAG_UPDATE.md](VALIDATED_RAG_UPDATE.md) for the earlier employment-law answer review (superseded by the all-topic review), installation, migration steps, test results and limitations.
