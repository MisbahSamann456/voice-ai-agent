from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uuid
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.models import Appointment, SessionLocal
from agent.llm_agent import process_intent
from services.tts import speak_sync
from services.stt import detect_language
from memory.session_store import get_session, save_session

app = FastAPI(title="Voice AI Agent")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class TextRequest(BaseModel):
    text: str
    session_id: str = None

@app.get("/")
def home():
    return {"status": "running", "message": "Voice AI Agent is ready"}

@app.post("/chat")
def chat(req: TextRequest):
    session_id = req.session_id or str(uuid.uuid4())

    # Detect language
    lang = detect_language(req.text)

    # Process intent with LLM
    intent = process_intent(req.text)

    # Save session context
    session = get_session(session_id)
    session["last_input"] = req.text
    session["last_intent"] = intent
    save_session(session_id, session)

    # Handle booking intent
    response_text = ""
    if intent.get("intent") == "book":
        # Check if patient name is provided
        patient_name = intent.get("patient_name")
        if not patient_name:
            response_text = "I'd be happy to help book an appointment! Could you please tell me your name?"
        else:
            db = SessionLocal()
            try:
                appt = Appointment(
                    patient_name=patient_name or "Unknown",
                    doctor_name=intent.get("doctor_name") or "General",
                    department=intent.get("department") or "General",
                    appointment_date=intent.get("date") or "TBD",
                    appointment_time=intent.get("time") or "TBD",
                    status="scheduled"
                )
                db.add(appt)
                db.commit()
                response_text = f"✓ Appointment confirmed!\nPatient: {appt.patient_name}\nDoctor: {appt.doctor_name}\nDepartment: {appt.department}\nDate: {appt.appointment_date}\nTime: {appt.appointment_time}"
            except Exception as e:
                response_text = f"Sorry, I couldn't book the appointment. Please try again with your name and appointment details."
                print(f"Database Error: {str(e)}")
            finally:
                db.close()
    elif intent.get("intent") == "cancel":
        response_text = "To cancel an appointment, please provide your appointment ID or name."
    elif intent.get("intent") == "check":
        patient_name = intent.get("patient_name")
        if patient_name:
            response_text = f"I'll check appointments for {patient_name}. Please wait..."
        else:
            response_text = "Could you tell me your name so I can check your appointments?"
    else:
        response_text = f"How can I assist you today? I can help you book, cancel, or check your clinical appointments."

    # Generate TTS audio
    audio_file = f"response_{session_id}.mp3"
    speak_sync(response_text, lang, audio_file)

    return {
        "session_id": session_id,
        "intent": intent,
        "response": response_text,
        "audio_file": audio_file,
        "language": lang
    }

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    session_id = str(uuid.uuid4())

    while True:
        data = await websocket.receive_text()
        lang = detect_language(data)
        intent = process_intent(data)

        response = f"Received: {data}. Intent: {intent.get('intent', 'unknown')}"
        await websocket.send_text(response)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
