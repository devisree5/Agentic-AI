# 🤖 Agentic AI Code Tutor - Research System

![IEEE Publishable](https://img.shields.io/badge/Research-Level-IEEE-brightgreen)
![Python](https://img.shields.io/badge/Python-3.9+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Ready-green)
![Multi-Agent](https://img.shields.io/badge/Architecture-Multi--Agent-orange)

An **IEEE-publishable** multi-agent AI system for teaching beginner programmers. This system uses a sophisticated multi-agent architecture with specialized AI agents for static analysis, error interpretation, learning path generation, and code scoring.

---

## 📋 Table of Contents

1. [Architecture](#-architecture)
2. [Project Structure](#-project-structure)
3. [Installation](#-installation)
4. [Configuration](#-configuration)
5. [Running the Application](#-running-the-application)
6. [API Documentation](#-api-documentation)
7. [Evaluation](#-evaluation)
8. [IEEE Research Paper Structure](#-ieee-research-paper-structure)

---

## 🧠 Architecture

```
                    ┌─────────────────────┐
                    │   Frontend (HTML)   │
                    └──────────┬──────────┘
                               │
                    ┌──────────▼──────────┐
                    │    FastAPI API      │
                    └──────────┬──────────┘
                               │
        ┌──────────────────────┼──────────────────────┐
        │                      │                      │
        ▼                      ▼                      ▼
┌───────────────┐    ┌─────────────────┐    ┌──────────────┐
│   Static      │    │   Scoring       │    │   Gemini     │
│   Analysis    │    │   Agent         │    │   LLM        │
│   (Pylint)    │    │   (Rules)       │    │   Service    │
└───────┬───────┘    └─────────────────┘    └──────┬───────┘
        │                                         │
        └────────────────────┬────────────────────┘
                             │
              ┌──────────────▼──────────────┐
              │     Agent Orchestrator      │
              └──────────────┬──────────────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
        ▼                    ▼                    ▼
┌───────────────┐    ┌─────────────────┐    ┌──────────────┐
│  Static       │    │ Interpretation  │    │   Learning   │
│  Analysis     │───▶│ Agent           │───▶│   Path       │
│  Agent        │    │ (LLM)           │    │   Agent      │
└───────────────┘    └─────────────────┘    └──────────────┘
```

### Four Specialized Agents

| Agent | Function | Technology |
|-------|----------|------------|
| **Static Analysis Agent** | Code quality analysis | Pylint |
| **Interpretation Agent** | Error explanation | Gemini LLM |
| **Learning Path Agent** | Learning suggestions | Gemini LLM |
| **Scoring Agent** | Quality scoring | Rule Engine |

---

## 📁 Project Structure

```
ai_code_tutor/
│
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── config.py               # Configuration management
│   ├── schemas.py              # Pydantic models
│   │
│   ├── agents/
│   │   ├── static_agent.py     # Pylint analysis
│   │   ├── interpretation_agent.py  # Error explanations
│   │   ├── learning_agent.py   # Learning paths
│   │   └── scoring_agent.py    # Code scoring
│   │
│   ├── services/
│   │   └── llm_service.py      # Gemini API integration
│   │
│   └── utils/
│       └── pylint_runner.py    # Pylint wrapper
│
├── frontend/
│   └── index.html              # Web interface
│
├── evaluation/
│   └── dataset.json            # Test dataset
│
├── requirements.txt            # Python dependencies
├── .env.example               # Environment template
└── README.md                  # This file
```

---

## ⚙️ Installation

### 1. Clone and Install Dependencies

```bash
# Navigate to project directory
cd ai_code_tutor

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Install Pylint

```bash
# Install pylint for static analysis
pip install pylint
```

---

## 🔑 Configuration

### 1. Get Gemini API Key

1. Go to [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Create a new API key
3. Copy the key

### 2. Configure Environment

```bash
# Copy the example environment file
copy .env.example .env

# Edit .env and add your API key
GEMINI_API_KEY=your_actual_api_key_here
GEMINI_MODEL=gemini-1.5-flash
```

---

## 🚀 Running the Application

### Start the Backend Server

```bash
# From project root
cd ai_code_tutor
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: **http://localhost:8000**

### API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

### Run the Frontend

Simply open `frontend/index.html` in a web browser, or serve it:

```bash
# Using Python's built-in server
cd frontend
python -m http.server 8080
```

Then open: **http://localhost:8080**

---

## 📖 API Documentation

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Root endpoint |
| GET | `/health` | Health check |
| POST | `/analyze` | Analyze Python code |
| GET | `/agents/status` | Agent status |
| POST | `/score-details` | Get detailed scoring |

### Example Request

```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "code": "x = 10\nprint(y)",
    "language": "python"
  }'
```

### Example Response

```json
{
  "errors": "...",
  "explanation": "...",
  "suggestions": "...",
  "score": 75,
  "level": "Intermediate"
}
```

---

## 📊 Evaluation

### Test Dataset

The evaluation dataset is in [`evaluation/dataset.json`](evaluation/dataset.json):

```json
[
  {
    "id": 1,
    "code": "print('Hello'",
    "error_type": "SyntaxError",
    "difficulty": "beginner"
  }
]
```

### Evaluation Metrics

1. **Error Detection Accuracy** - Does the system detect all errors?
2. **Explanation Clarity** - Human rating 1-5
3. **Learning Path Quality** - Relevance of suggestions
4. **Scoring Consistency** - Correlation with pylint scores

---

## 📝 IEEE Research Paper Structure

This system is designed to support the following paper structure:

1. **Introduction**
   - Problem statement
   - Research contributions
   
2. **Related Work**
   - Existing AI tutoring systems
   - Code analysis tools
   
3. **Proposed Agentic Architecture**
   - Multi-agent system design
   - Agent communication protocol
   
4. **Multi-Agent Design**
   - Static Analysis Agent
   - Interpretation Agent
   - Learning Path Agent
   - Scoring Agent
   
5. **Implementation**
   - Technology stack
   - API design
   
6. **Experimental Evaluation**
   - Dataset description
   - Evaluation metrics
   
7. **Results & Discussion**
   - Performance analysis
   - User feedback
   
8. **Conclusion**
   - Summary
   - Future work

---

## 🔬 Research Novelty Points

- **Multi-Agent Architecture**: Novel use of specialized agents for educational purposes
- **Automated Error Interpretation**: LLM-powered explanations for beginners
- **Personalized Learning Paths**: Dynamic suggestions based on code analysis
- **Quantitative Scoring**: Rule-based scoring system with skill level classification

---

## 📄 License

This project is for research and educational purposes.

---

## 🙏 Acknowledgments

- Google Gemini API for LLM capabilities
- Pylint for static analysis
- FastAPI for REST API framework
