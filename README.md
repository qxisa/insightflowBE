# InsightFlow Backend

A FastAPI-based backend for the InsightFlow analytics platform. This handles file parsing (Pandas) and AI generation (Gemini API) on the server side.

## Structure

- `main.py`: The entry point for the API.
- `services/`: Contains logic for Data Processing and AI.
- `models.py`: Pydantic models for data validation.

## Setup

1. **Install Python 3.10+**
2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Configure Environment:**
   Rename `.env.example` to `.env` and add your Google Gemini API Key.

## Running

```bash
python main.py
```

The server will start at `http://localhost:8000`.
Documentation is available automatically at `http://localhost:8000/docs`.
