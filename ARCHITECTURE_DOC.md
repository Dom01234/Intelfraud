# Proposed Architecture: AI-Driven Job Scam Detection System

## 1. Executive Summary
The **"When Recruitment Turns Fraudulent"** framework is designed as a modular, multi-layered system that combines classical Machine Learning (ML) with advanced Natural Language Processing (NLP) and real-time Company Intelligence. The system operates on a client-server architecture, ensuring scalability and separation of concerns between the user interface, detection logic, and data management.

## 2. High-Level Architecture Diagram

The following diagram illustrates the data flow and interaction between system components:

```mermaid
graph TD
    User[User / Job Seeker] -->|Input: Job Text/Email| Frontend[Streamlit Frontend Dashboard]
    
    subgraph "Presentation Layer"
        Frontend -->|Visuals: Gauge, Charts, Reports| User
    end

    Frontend -->|REST API Request (JSON)| Backend[FastAPI Backend Server]

    subgraph "Application Logic Layer"
        Backend -->|Route Request| MLEngine[ML Engine & Orchestrator]
        
        MLEngine -->|Text Analysis| NLP[NLP Preprocessing & TF-IDF]
        MLEngine -->|Prediction| Model[Random Forest Classifier]
        MLEngine -->|Explanation| XAI[LIME & Rule-Based XAI]
        
        MLEngine -->|Entity Extraction| Intel[Company Intelligence Module]
    end

    subgraph "Intelligence Layer"
        Intel -->|Named Entity Recognition| SpaCy[spaCy NER Model]
        Intel -->|Domain Verification| Whois[WHOIS Lookup & Domain Age]
        Intel -->|Legitimacy Check| KB[Knowledge Base & Blacklist]
    end

    subgraph "Data Layer"
        Backend -->|Store Results| DB[(SQLite Database)]
        DB <-->|ORM| SQLAlchemy
    end

    MLEngine -->|Risk Score & Intelligence| Backend
    Backend -->|JSON Response| Frontend
```

## 3. Detailed Component Description

### A. Presentation Layer (Frontend)
- **Technology**: Streamlit (Python)
- **Role**: Serves as the interactive interface for users to submit job descriptions and view analysis results.
- **Key Features**:
  - **Input Interface**: Accepts raw text from emails, WhatsApp, or job portals.
  - **Real-time Visualization**: Uses **Plotly** to render dynamic gauge charts for risk scores and distribution graphs for historical trends.
  - **Report Generation**: Uses **FPDF** to create downloadable PDF investigation reports for evidence.

### B. Application Layer (Backend API)
- **Technology**: FastAPI (Python)
- **Role**: Acts as the central controller, exposing RESTful endpoints (`/predict`, `/history`) to handle requests.
- **Key Features**:
  - **Asynchronous Processing**: Handles multiple requests efficiently.
  - **Data Validation**: Uses **Pydantic** schemas to ensure input integrity.
  - **Orchestration**: Coordinates calls between the ML model, intelligence module, and database.

### C. Core Intelligence Layer (The "Brain")
This layer contains the advanced logic that differentiates this tool from simple keyword matchers.

1.  **ML Engine (Scam Detection Model)**
    - **Algorithm**: Random Forest Classifier trained on TF-IDF vectors.
    - **Function**: Classifies text as "Scam" or "Legit" based on statistical language patterns.
    - **Training Data**: Synthetic and curated datasets of real recruitment fraud cases.

2.  **Company Intelligence Module (New Enhancement)**
    - **Technology**: spaCy (NER), python-whois, Regex.
    - **Function**:
        - **Profile Extraction**: Extracts Company Name, Role, Industry, and Contact Details.
        - **Legitimacy Analysis**: Checks if the extracted company is a known legitimate entity or in a blacklist.
        - **Domain Age Analysis**: Queries WHOIS data to detect "freshly created" domains (a common scam signal).
        - **Email Mismatch Detection**: Flags inconsistencies (e.g., "Amazon" hiring from `@gmail.com`).

3.  **Explainable AI (XAI) Module**
    - **Technology**: LIME (Local Interpretable Model-agnostic Explanations).
    - **Function**: Provides transparency by highlighting exactly *which words* (e.g., "processing fee", "urgent") contributed to the fraud score. This is crucial for user trust and Viva defense.

### D. Data Persistence Layer
- **Technology**: SQLite with SQLAlchemy ORM.
- **Role**: Stores historical scan data for trend analysis and reporting.
- **Entities**:
  - **ScamCase**: Records input text, risk score, extracted entities, and timestamps.
  - **Blacklist**: Stores known malicious domains and phone numbers.

## 4. Data Flow Process
1.  **Input**: User pastes a job message into the Dashboard.
2.  **Processing**:
    - The text is sent to the Backend API.
    - **Step 1 (ML)**: The model predicts a base probability (e.g., 60% Scam).
    - **Step 2 (Intelligence)**: The system detects the domain is created 2 days ago (+15% Risk) and the email is free/public (+10% Risk).
    - **Step 3 (XAI)**: LIME identifies "registration fee" as a key trigger.
3.  **Scoring**: The final Risk Score is calculated (e.g., 85% - High Risk).
4.  **Output**: The Frontend displays the "High Risk" alert, the "Risk Gauge," and a breakdown of *why* it was flagged (e.g., "Company Analysis: New Domain Detected").

## 5. Technology Stack Summary

| Component | Technology | Purpose |
| :--- | :--- | :--- |
| **Language** | Python 3.9+ | Core logic and scripting |
| **Frontend** | Streamlit | Web UI and Data Visualization |
| **Backend** | FastAPI, Uvicorn | High-performance API server |
| **ML & NLP** | Scikit-learn, NLTK, spaCy | Classification and Entity Recognition |
| **Database** | SQLite, SQLAlchemy | Lightweight, relational data storage |
| **Visuals** | Plotly Express/Graph Objects | Interactive charts and gauges |
| **XAI** | LIME | Model interpretability |
| **Intelligence** | python-whois | Domain registration analysis |

---
*This architecture ensures the system is **scalable**, **explainable**, and **robust** against evolving scam tactics.*
