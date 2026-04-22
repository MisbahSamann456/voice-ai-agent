import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SYSTEM_PROMPT = """You are a helpful medical appointment booking assistant.
Extract the following from user input and return ONLY valid JSON:
{
    "intent": "book" or "cancel" or "check",
    "patient_name": "name if mentioned",
    "doctor_name": "doctor name if mentioned",
    "department": "department like cardiology, general, dental, etc.",
    "date": "preferred date",
    "time": "preferred time"
}

If information is missing, use null for that field.
"""

def process_intent(text: str) -> dict:
    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Extract intent from: {text}"}
            ],
            temperature=0.3,
            max_tokens=200
        )
        result = response.choices[0].message.content.strip()
        # Clean up markdown code blocks if present
        result = result.replace("```json", "").replace("```", "").strip()
        return json.loads(result)
    except Exception as e:
        return {"intent": "unknown", "error": str(e)}
