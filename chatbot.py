import requests
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import torch

MODEL_NAME = "google/flan-t5-large"

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)

HIGH_URGENCY = [
    "chest pain", "difficulty breathing", "heart attack",
    "stroke", "fainting", "unconscious", "vomiting blood"
]

MEDIUM_URGENCY = [
    "fever", "high fever", "infection", "weakness",
    "dizziness", "severe headache", "body pain"
]

TOPIC_MAP = {
    "fever": "Fever",
    "chest pain": "Chest_pain",
    "blood pressure": "Blood_pressure",
    "cholesterol": "Cholesterol",
    "diabetes": "Diabetes",
    "headache": "Headache",
    "infection": "Infection"
}

def ask_ai(question):
    q = question.lower()

    urgency = "LOW"
    if any(k in q for k in HIGH_URGENCY):
        urgency = "HIGH"
    elif any(k in q for k in MEDIUM_URGENCY):
        urgency = "MEDIUM"

    wiki_text = ""
    for key in TOPIC_MAP:
        if key in q:
            try:
                url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{TOPIC_MAP[key]}"
                r = requests.get(url, headers={"User-Agent": "AI-Medical-Bot"}, timeout=5)
                if r.status_code == 200:
                    wiki_text = r.json().get("extract", "")
            except:
                pass
            break

    prompt = (
        "You are a medical information assistant.\n"
        "Explain clearly in simple bullet points.\n"
        "Do not diagnose or prescribe medicine.\n\n"
        f"Question: {question}\n\n"
        "Answer:"
    )

    inputs = tokenizer(prompt, return_tensors="pt", truncation=True)

    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=200,
            do_sample=True,
            temperature=0.8,
            top_p=0.9,
            repetition_penalty=1.1
        )

    ai_text = tokenizer.decode(outputs[0], skip_special_tokens=True)

    response = ""

    if urgency == "HIGH":
        response += "🚨 URGENT: Seek immediate medical attention.\n\n"
    elif urgency == "MEDIUM":
        response += "⚠️ IMPORTANT: Doctor consultation recommended.\n\n"
    else:
        response += "ℹ️ General medical information:\n\n"

    if wiki_text:
        response += wiki_text + "\n\n"

    response += ai_text + "\n\n"

    if urgency == "HIGH":
        response += "👉 Please go to the nearest hospital immediately."
    elif urgency == "MEDIUM":
        response += "👉 Monitor symptoms and consult a doctor if they persist."
    else:
        response += "👉 Let me know if you want to know more."

    return response
