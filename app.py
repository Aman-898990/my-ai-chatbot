from flask import Flask, request, jsonify
from flask_cors import CORS
import anthropic
import os

app = Flask(__name__)
CORS(app)  # Isse frontend backend se baat kar payega

# Apni API key yahan environment variable se aayegi (safe rehne ke liye)
API_KEY = os.environ.get("ANTHROPIC_API_KEY", "YAHAN_APNI_API_KEY_DAALO")

client = anthropic.Anthropic(api_key=API_KEY)

# Har user ki chat history yaad rakhne ke liye (simple in-memory storage)
chat_histories = {}

@app.route("/")
def home():
    return "AI Chatbot Backend chal raha hai! ✅"

@app.route("/chat", methods=["POST"])
def chat():
    data = request.json
    user_message = data.get("message", "")
    session_id = data.get("session_id", "default")

    if not user_message:
        return jsonify({"error": "Message khali hai"}), 400

    # Agar is session ki history nahi hai to nayi banao
    if session_id not in chat_histories:
        chat_histories[session_id] = []

    # User ka naya message history mein add karo
    chat_histories[session_id].append({"role": "user", "content": user_message})

    try:
        # AI ko poori history bhejo taaki use context yaad rahe
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=1024,
            messages=chat_histories[session_id]
        )

        ai_reply = response.content[0].text

        # AI ka jawab bhi history mein save karo
        chat_histories[session_id].append({"role": "assistant", "content": ai_reply})

        return jsonify({"reply": ai_reply})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/reset", methods=["POST"])
def reset():
    data = request.json
    session_id = data.get("session_id", "default")
    chat_histories[session_id] = []
    return jsonify({"status": "reset ho gaya"})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
