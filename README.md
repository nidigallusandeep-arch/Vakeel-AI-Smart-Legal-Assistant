# ⚖️ Vakeel AI – Smart Legal Assistant Using RAG

An AI-powered multilingual legal information assistant that makes Indian laws, legal rights, and legal documents easier to understand using Generative AI and Retrieval-Augmented Generation.

## 🌐 Live Demo

🚀 [Access Vakeel AI](https://vakeel-ai-smart-legal-assistant-d8wkxaqzgzsronkawzvlru.streamlit.app/)

## 📖 Table of Contents

- Project Overview
- Problem Statement
- Project Objectives
- Key Features
- System Architecture
- Project Workflow
- Technologies Used
- Knowledge Base
- Project Structure
- Installation and Setup
- Streamlit Cloud Deployment
- Example Questions
- Testing and Validation
- Challenges and Solutions
- Applications
- Learning Outcomes
- Future Enhancements
- Disclaimer
- Author

---

## 📌 Project Overview

Vakeel AI is an intelligent legal information assistant developed using Retrieval-Augmented Generation (RAG), Large Language Models (LLMs), and Natural Language Processing (NLP).

The application allows users to ask questions about Indian laws, understand complex legal concepts, analyze uploaded legal documents, and explore their legal rights through an interactive chatbot.

Instead of relying entirely on an LLM's general knowledge, Vakeel AI retrieves relevant information from its legal knowledge base and uses it to generate context-aware responses with source references.

The application also supports multilingual communication, voice-based interaction, and a modern chat interface.

---

## ❓ Problem Statement

Many people in India face difficulties in understanding laws and legal procedures due to:

- Complex legal terminology.
- Limited awareness of legal rights.
- Difficulty finding relevant legal information.
- Expensive professional legal consultations.
- Time-consuming legal research.
- Language barriers.
- Difficulty understanding legal documents.

Vakeel AI addresses these challenges by providing a centralized legal information platform that delivers simple, accessible, and source-based explanations.

---

## 🎯 Project Objectives

- Develop an intelligent AI-powered legal information assistant.
- Simplify complex Indian legal concepts.
- Improve awareness of legal rights and responsibilities.
- Retrieve relevant information from official legal documents.
- Generate context-aware responses using RAG.
- Support English, Telugu, and Hindi communication.
- Enable voice-based conversations.
- Help users understand uploaded legal documents.
- Reduce unsupported AI-generated legal claims.
- Minimize unnecessary API usage.
- Deploy the application through a cloud platform.

---

## ✨ Key Features

### 1. Intelligent Legal Chatbot

Users can ask questions related to Indian laws, legal rights, legal terminology, and general legal procedures.

### 2. Retrieval-Augmented Generation

The system retrieves relevant legal passages before generating an answer, improving the grounding and relevance of responses.

### 3. Multilingual Support

The application supports:

- English
- Telugu
- Hindi
- English and Telugu combined

### 4. Voice Conversation

- Speech-to-text conversion.
- Automatic question submission.
- Text-to-speech responses.
- Continuous voice conversation.
- Read-aloud functionality.
- Adjustable speaking speed.

Voice availability and quality depend on the browser,
device, and configured speech provider.

### 5. Legal Document Analysis

Users can upload readable PDF documents and ask questions about their contents.

Examples include:

- Rental agreements.
- Employment contracts.
- Legal notices.
- Business agreements.
- Consumer-related documents.

### 6. Legal Answer Validation

A LangGraph-based review workflow checks generated responses against retrieved references.

If a draft cannot be adequately supported, the system
withholds the draft and provides available reference
information instead.

### 7. Jurisdiction-Aware Retrieval

The system considers relevant state information when selecting supported Telangana and Andhra Pradesh tenancy references.

### 8. API Optimization

- Fast and Advanced response modes.
- Context size management.
- Session-based response caching.
- Bounded retry handling.
- API rate-limit protection.
- Local source-backed definitions.

Supported basic statute definitions can be answered
without consuming Groq API quota.

### 9. Premium User Interface

- Responsive chat interface.
- Dark and light themes.
- Conversation history.
- Search conversations.
- Rename and delete conversations.
- Copy responses.
- Regenerate answers.
- Interactive legal topic cards.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[User: Text or Voice Question] --> B[Streamlit Chat Interface]
    B --> C[Question Understanding]
    C --> D{Supported Basic Definition?}
    D -->|Yes| E[Local Source-Backed Definition]
    D -->|No| F[Query Planning]
    F --> G[Legal Knowledge Base]
    G --> H[BM25 or Hybrid Retrieval]
    H --> I[Relevant Legal Passages]
    I --> J[Groq LLM Generation]
    J --> K[LangGraph Answer Review]
    K --> L{Adequately Supported?}
    L -->|Yes| M[Source-Linked Response]
    L -->|No| N[Bounded Revision or Reference Fallback]
    E --> O[Final Chat Response]
    M --> O
    N --> O
    O --> P[Text or Voice Output]
```

---

## 🔄 End-to-End Project Workflow

### Phase 1: Data Collection

Legal reference documents are collected from official Indian government publications and legal information sources.

### Phase 2: Document Processing

Legal documents are converted into searchable text while retaining metadata such as:

- Document title.
- Source URL.
- Page number.
- Legal category.
- Jurisdiction.

### Phase 3: Text Chunking

Large documents are divided into smaller passages for efficient retrieval.

### Phase 4: Indexing

The processed passages are indexed using BM25 keyword search.

Optional semantic retrieval uses Hugging Face embeddings
and FAISS vector search.

### Phase 5: Query Processing

The system analyzes the user's question, identifies relevant legal topics, and prepares focused retrieval queries.

### Phase 6: Context Retrieval

Relevant legal passages are retrieved based on the question and available jurisdiction information.

### Phase 7: Answer Generation

The retrieved context is passed to a Groq-hosted LLM to generate a context-aware answer.

### Phase 8: Answer Verification

The LangGraph workflow reviews the generated legal claims against the retrieved references.

Unsupported drafts are withheld instead of being
published as reliable legal conclusions.

### Phase 9: Response Presentation

The final response is presented through the chat interface with:

- Simple explanations.
- Source references.
- Supporting excerpts.
- Relevant page numbers when available.
- Optional voice playback.

---

## 🛠️ Technology Stack

| Category | Technology |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| UI Development | HTML, CSS, JavaScript |
| LLM Provider | Groq API |
| Default LLM | GPT-OSS 120B |
| Generative AI | Large Language Models |
| AI Workflow | LangGraph |
| Retrieval | Retrieval-Augmented Generation |
| Keyword Search | BM25 |
| Semantic Search | Hugging Face Embeddings |
| Vector Search | FAISS |
| PDF Processing | PyPDF |
| Voice Recognition | Browser Speech API / Groq Whisper |
| Voice Synthesis | Device Speech / Optional Hosted Speech |
| Version Control | Git and GitHub |
| Deployment | Streamlit Community Cloud |

---

## 📚 Legal Knowledge Base

| Legal Category | Topics |
|---|---|
| Indian Constitution | Constitutional provisions and rights |
| Fundamental Rights | Equality, freedom and protections |
| Criminal Law | BNS |
| Criminal Procedure | BNSS |
| Evidence Law | BSA |
| Consumer Protection | Consumer rights and complaints |
| Cyber Laws | Digital privacy and cybercrime |
| Family Law | Marriage and family-related laws |
| Women and Children | Legal protections and welfare |
| Property Law | Property, tenancy and rental matters |
| Labour Law | Employment and wage-related laws |
| Contract Law | Agreements and contractual obligations |
| Right to Information | RTI-related information |
| Legal Aid | Legal assistance and support |
| Dispute Resolution | Arbitration and mediation |

### Official Reference Sources

- India Code — https://www.indiacode.nic.in/
- Ministry of Home Affairs — https://www.mha.gov.in/
- Ministry of Labour and Employment — https://labour.gov.in/
- National Legal Services Authority — https://nalsa.gov.in/

The application uses a bundled legal reference snapshot.
It is not a continuously updated official legal database.

---

## 📂 Project Structure

```text
Vakeel-AI-Smart-Legal-Assistant/
│
├── app.py
├── native_app.py
├── workspace.py
├── rag_core.py
├── question_router.py
├── answer_review.py
├── reference_fallback.py
├── source_definitions.py
├── api_budget.py
├── legal_updates.py
├── labour_updates.py
├── tenancy_updates.py
├── speech_core.py
│
├── cloud_ui/
│   ├── index.html
│   ├── style.css
│   ├── app.js
│   ├── bridge.js
│   ├── voice.js
│   ├── voice-quality.js
│   └── voice-detector.js
│
├── data/
│   └── Vakeel_AI_Lightweight_RAG_Dataset.zip
│
├── tests/
├── .streamlit/
│   └── config.toml
│
├── .env.example
├── .gitignore
├── requirements.txt
├── requirements-semantic.txt
├── docs/
├── notebooks/
└── README.md
```

### Important Modules

| File | Responsibility |
|---|---|
| app.py | Main application entry point |
| rag_core.py | Document retrieval and RAG operations |
| workspace.py | Conversation and request management |
| question_router.py | Query planning and topic identification |
| answer_review.py | AI answer validation |
| source_definitions.py | Local statutory definition retrieval |
| api_budget.py | API usage and retry management |
| speech_core.py | Voice processing |
| legal_updates.py | Dated legal reference information |
| labour_updates.py | Employment-related references |
| tenancy_updates.py | Jurisdiction-aware rental references |

---

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/nidigallusandeep-arch/Vakeel-AI-Smart-Legal-Assistant.git

cd Vakeel-AI-Smart-Legal-Assistant
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
```

### 3. Activate the virtual environment

Mac/Linux:

```bash
source .venv/bin/activate
```

Windows:

```bash
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

Optional semantic search:

```bash
pip install -r requirements-semantic.txt
```

### 5. Configure the Groq API key

Create a `.env` file:

```env
GROQ_API_KEY=your_actual_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

Generate an API key from:

https://console.groq.com/keys

Never commit API keys to GitHub.

### 6. Run the application

```bash
python -m streamlit run app.py
```

Open:

http://localhost:8501

---

## ☁️ Streamlit Cloud Deployment

1. Push the project to GitHub.
2. Open https://share.streamlit.io/
3. Sign in with GitHub.
4. Create a new application.
5. Select the project repository.
6. Select the `main` branch.
7. Set `app.py` as the main file.
8. Configure API credentials in Secrets.
9. Deploy the application.

### Streamlit Secrets

```toml
GROQ_API_KEY = "your_actual_api_key"
GROQ_MODEL = "openai/gpt-oss-120b"
```

---

## 💬 Example Questions

### Basic Questions

- What is BNS?
- What is BNSS?
- What is the RTI Act?
- What is the Consumer Protection Act?
- What is the Code on Wages?

### Advanced Questions

- What is the difference between BNS and IPC?
- What legal remedies may be available when an employer fails to pay salary?
- What are the legal protections against domestic violence?
- What remedies can a consumer explore after receiving a defective product?
- What legal options may be available in a Telangana rental deposit dispute?
- What documents should I collect before discussing a legal dispute with an advocate?

### Telugu Questions

- భారత రాజ్యాంగం అంటే ఏమిటి?
- BNS అంటే ఏమిటి?
- వినియోగదారుల హక్కులు ఏమిటి?

---

## 🧪 Testing and Validation

| Test Category | Status |
|---|---|
| Python Automated Tests | 98/98 Passed |
| JavaScript Test Scripts | 4/4 Passed |
| Legal Document Retrieval | Passed |
| Multilingual Retrieval | Passed |
| Jurisdiction-Aware Retrieval | Passed |
| Source Citation Handling | Passed |
| Unsupported Draft Protection | Passed |
| API Rate-Limit Handling | Passed |
| Local Statutory Definitions | Passed |
| Simulated Voice Interaction | Passed |

### Run Tests

```bash
PYTHONPATH=. python -m unittest discover -s tests -v
```

Hosted-provider and voice behavior were tested using
simulated responses where appropriate.

These tests do not constitute independent professional
legal verification.

---

## 🧩 Challenges and Solutions

| Challenge | Solution Implemented |
|---|---|
| Complex legal questions | Focused query planning |
| Irrelevant document retrieval | Topic-based retrieval |
| AI hallucinations | Source-grounded answer review |
| Different state laws | Jurisdiction-aware retrieval |
| API rate limits | Context budgets and retry handling |
| Repeated questions | Session-based caching |
| Basic definitions consuming API quota | Local source-backed answers |
| Multilingual queries | Language-aware query handling |
| Voice interaction problems | Speech detection and voice playback management |

---

## 👥 Target Users

- Students.
- Legal studies beginners.
- Employees.
- Consumers.
- Tenants.
- Researchers.
- People seeking general legal information.

---

## 🔐 Privacy and Responsible AI

- API credentials are managed through environment variables or Streamlit Secrets.
- Uploaded document retrieval is isolated by session.
- Relevant uploaded passages are sent to the hosted model only through the configured document-consent workflow.
- Generated legal answers are reviewed against available references.
- Unsupported drafts are withheld.
- Conversation data is session-based and should not be treated as permanent cloud storage.

Users should avoid uploading unnecessary sensitive or
confidential personal information.

---

## 🎓 Learning Outcomes

Through this project, I gained practical experience in:

- Retrieval-Augmented Generation architecture.
- Large Language Model integration.
- Natural Language Processing.
- Prompt engineering.
- Document processing.
- Keyword and semantic retrieval.
- LangGraph-based AI workflows.
- Multilingual AI applications.
- Voice-based AI interaction.
- API optimization.
- Responsible AI development.
- Frontend and backend development.
- Automated testing.
- GitHub version control.
- Cloud deployment.

---

## 🔮 Future Enhancements

- Regular legal knowledge base updates.
- Real-time access to official legal publications.
- Supreme Court and High Court judgment retrieval.
- OCR support for scanned legal documents.
- More regional languages.
- Advanced legal document comparison.
- Legal entity and clause extraction.
- User authentication.
- Persistent conversation storage.
- Improved retrieval and answer evaluation.
- Independent expert legal review.

---

## ⚠️ Disclaimer

Vakeel AI is an educational legal information assistant
and does not provide professional legal advice.

The application may contain incomplete or outdated
information. Legal applicability depends on the facts,
jurisdiction, dates, and current law.

Users should consult a qualified legal professional
before making important legal decisions.

---

## 👨‍💻 Author

**Sandeep Nidigallu**

Aspiring Data Scientist | Generative AI Developer |
Machine Learning Enthusiast

### Technical Interests

- Data Science
- Machine Learning
- Deep Learning
- Natural Language Processing
- Generative AI
- Large Language Models
- Retrieval-Augmented Generation
- Agentic AI

🔗 [GitHub Profile](https://github.com/nidigallusandeep-arch)

🌐 [Live Project](https://vakeel-ai-smart-legal-assistant-d8wkxaqzgzsronkawzvlru.streamlit.app/)

---

## ⭐ Support

If you find this project useful, please consider
starring the repository.

Suggestions, feedback, and contributions are welcome.

---

**Vakeel AI — Making legal information accessible,
understandable, and source-based through Artificial Intelligence.**
