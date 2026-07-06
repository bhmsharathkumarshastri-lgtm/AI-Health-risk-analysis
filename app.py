from flask import Flask, render_template, request, jsonify
from chatbot import ask_ai

app = Flask(__name__)

def analyze_risk(data):
    score = 0
    reasons = []

    if data["age"] > 55:
        score += 15
        reasons.append("Age above 55 increases heart risk")

    if data["trestbps"] > 140:
        score += 20
        reasons.append("High blood pressure detected")

    if data["chol"] > 240:
        score += 20
        reasons.append("High cholesterol level")

    if data["fbs"] == 1:
        score += 10
        reasons.append("High fasting blood sugar")

    if data["thalach"] < 100:
        score += 10
        reasons.append("Low maximum heart rate")

    if data["exang"] == 1:
        score += 15
        reasons.append("Chest pain during exercise")

    if data["oldpeak"] > 2.0:
        score += 10
        reasons.append("High heart stress level (oldpeak)")

    if score >= 60:
        level = "HIGH"
        color = "risk-high"
    elif score >= 30:
        level = "MEDIUM"
        color = "risk-medium"
    else:
        level = "LOW"
        color = "risk-low"

    return {
        "score": score,
        "level": level,
        "color": color,
        "reasons": reasons
    }

@app.route("/chatbot")
def chatbot_page():
    return render_template("chatbot.html")

@app.route("/", methods=["GET", "POST"])
def index():
    risk = None

    if request.method == "POST":
        form_data = {
            "age": int(request.form["age"]),
            "trestbps": int(request.form["trestbps"]),
            "chol": int(request.form["chol"]),
            "fbs": int(request.form["fbs"]),
            "thalach": int(request.form["thalach"]),
            "exang": int(request.form["exang"]),
            "oldpeak": float(request.form["oldpeak"])
        }

        risk = analyze_risk(form_data)

    return render_template("index.html", risk=risk)

@app.route("/chat", methods=["POST"])
def chat():
    msg = request.json.get("message", "")
    reply = ask_ai(msg)
    return jsonify({"reply": reply})

if __name__ == "__main__":
    app.run(debug=True)
