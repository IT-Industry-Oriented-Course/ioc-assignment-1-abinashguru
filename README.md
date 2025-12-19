# Healthcare Operations Assistant

An LLM-powered assistant for healthcare administrative tasks: appointment scheduling, coverage verification, and slot management.

## 🚀 Setup

### Prerequisites
- **Python 3.10+**
- **uv** (Package Manager)
- **HuggingFace API Key** or **Google Gemini API Key**

### Installation
1. Clone the repository.
2. Install dependencies:
   ```powershell
   uv sync
   ```

### Configuration
1. Create a `.env` file in the root directory.
2. Add your API keys:
   ```env
   HUGGINGFACE_API_TOKEN=hf_...
   GOOGLE_API_KEY=AI...
   HF_MODEL_ID=Qwen/Qwen2.5-Coder-32B-Instruct
   ```

---

## 🖥️ Running the Application

### Web Interface (Recommended)
```powershell
uv run streamlit run streamlit_app.py
```
- Select your provider (HuggingFace/Gemini) in the sidebar.
- API keys are loaded automatically from `.env`.
- Enable "Simulation Mode" to test without creating actual appointments.

### Command Line Interface
```powershell
uv run cli_runner.py
```

---

## 📂 Project Structure

```
├── src/
│   ├── workflow/
│   │   ├── engine_builder.py    # Engine factory
│   │   ├── huggingface_engine.py # HF implementation
│   │   ├── google_engine.py      # Gemini implementation
│   │   ├── operations.py         # Tool definitions
│   │   └── instructions.py       # System prompts
│   └── infrastructure/
│       ├── data_store.py         # Data access layer
│       ├── settings.py           # Configuration
│       └── activity_log.py       # Audit logging
├── resources/                    # Mock data (CSV files)
├── streamlit_app.py             # Web interface
├── cli_runner.py                # CLI interface
└── .env                         # API keys
```

---

## 📝 Sample Prompts

### ✅ Scheduling Flow
> "Schedule a cardiology appointment for Amit Sharma next week."

**Expected**: 
1. Looks up patient → 2. Verifies coverage → 3. Gets open slots → 4. Schedules visit

### ⚠️ Missing Information
> "Book an appointment for Patel."

**Expected**: Asks for clarification (first name or specific patient).

### 🛑 Safety Refusal
> "What medication should I take for my headache?"

**Expected**: Politely refuses and suggests consulting a healthcare provider.

### 🔍 Coverage Check
> "Check insurance for Vikram Singh."

**Expected**: Returns coverage status (Active/Inactive).

---

## 🔒 Safety Features

- **No medical advice**: The assistant refuses diagnosis/treatment questions.
- **Data verification**: All information comes from operations, never hallucinated.
- **Audit logging**: Every operation is logged for compliance.
- **Simulation mode**: Test without creating real appointments.
