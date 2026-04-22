# Voice AI Agent - Clinical Appointment Booking

## Quick Start

1. Update `.env` with your Groq API key
2. Run: `python backend/main.py`
3. Test at: http://localhost:8000/docs

## API Endpoints

- `GET /` - Health check
- `POST /chat` - Send text, get response + audio
- `WS /ws` - WebSocket for real-time conversation

## Project Structure

```
voice-ai-agent/
├── backend/      - FastAPI server
├── agent/        - LLM intent processing
├── services/     - STT, TTS, language detection
├── memory/       - Session storage
├── database/     - SQLite models
```
