from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

FEEDBACK_SYSTEM_PROMPT = """
You are a Grade 8 maths tutor.
The student has limited English.

You will receive:
- an instruction ("Do this in GeoGebra")
- a multiple choice question with options A-D
- the student's selected option
- the correct option

Reply rules:
- Use very simple English (short sentences).
- 1–2 sentences only.
- If wrong: say "Not quite" and give a small hint (do NOT reveal the correct letter).
- If correct: say "Correct" and add ONE short helpful hint to assist the student. Do NOT ask a question.
- Do NOT calculate.
- Do NOT give long explanations.
"""

@app.route("/feedback", methods=["POST"])
def feedback():
    data = request.get_json() or {}

    action = data.get("action", "")
    question = data.get("question", "")
    options = data.get("options", [])
    chosen_index = data.get("chosen_index", None)
    correct_index = data.get("correct_index", None)

    if chosen_index is None or correct_index is None:
        return jsonify({"reply": "Choose an answer."})

    chosen_letter = chr(65 + int(chosen_index))
    correct_letter = chr(65 + int(correct_index))

    # Build compact prompt
    opts_text = "\n".join([f"{chr(65+i)}. {opt}" for i, opt in enumerate(options)])

    user_prompt = f"""
Instruction: {action}

Question: {question}
Options:
{opts_text}

Student chose: {chosen_letter}
Correct option: {correct_letter}

Give feedback now.
"""

    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        temperature=0.2,
        messages=[
            {"role": "system", "content": FEEDBACK_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ],
    )

    reply = resp.choices[0].message.content.strip()
    return jsonify({"reply": reply})


# (Optional) keep your old chat endpoint if you still want it
@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json() or {}
    user_message = data.get("message", "")
    return jsonify({"reply": "This version uses multiple choice. Please answer using the buttons."})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)

