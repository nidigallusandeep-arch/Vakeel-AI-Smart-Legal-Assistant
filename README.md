
# Vakeel AI – Smart Legal Assistant Using RAG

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
- Real-time streaming AI responses.
- Context-aware legal explanations.
- General knowledge support.
- Follow-up question handling.

### Advanced RAG System

- Legal document retrieval.
- BM25 keyword search.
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
- Document summarization.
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
34 source documents and 4,239 extracted document pages.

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
| Groq API | LLM inference |
| Hugging Face | Multilingual embedding models |
| FAISS | Vector similarity search |
| BM25 | Keyword-based retrieval |
| Whisper | Speech-to-text conversion |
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
      Query Processing
            |
            v
     Legal Knowledge Base
            |
            v
     BM25 + Semantic Search
            |
            v
   Relevant Legal Information
            |
            v
       Context Generation
            |
            v
          Groq LLM
            |
            v
    AI Response with Sources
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
Groq LLM Response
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
├── rag_core.py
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

- LangGraph-based legal AI agents.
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
