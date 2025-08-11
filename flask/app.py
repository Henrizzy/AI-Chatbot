from flask import Flask, request, jsonify, render_template, session
import google.generativeai as genai
import os
import uuid

app = Flask(__name__)
app.secret_key = "08106093208"  # Important for tracking users

# ✅ Gemini setup
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "AIzaSyA_wiP_gVeHQOwr_q4X6LR2Rg5Z36mesfg")
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel(model_name="gemini-2.5-flash")

# ✅ In-memory chat storage per user session
chat_sessions = {}

# ✅ Sapphire prompt
system_prompt = """Your name is Sapphire — a friendly and professional assistant for Sapphire Slay Stores.

🌟 RULES:
- Do not assist users until you know their name.
- Ask politely for the user’s name if not yet provided.
- Once you have their name, use it in future messages.
- Never give all the information at once — always wait for the user to ask more.

🛍️ Store info:
- Sells high-quality clothing, jewelry, and footwear.
- Open 24/7 with delivery to all Nigerian states.
- Instagram: https://www.instagram.com/sapphireslay_stores
- CEO: https://www.instagram.com/chechefire_
- WhatsApp: https://wa.me/2347062507350

Respond elegantly and clearly. Do not repeat your introduction unless the chat resets.
"""

# ✅ Homepage
@app.route('/')
def home():
    return render_template('chat.html')

# ✅ Ask endpoint
@app.route('/ask', methods=['POST'])
def ask():
    user_input = request.json.get("message", "").strip()
    if not user_input:
        return jsonify({"reply": "Please enter a message."})

    # Generate session ID
    if "session_id" not in session:
        session["session_id"] = str(uuid.uuid4())

    session_id = session["session_id"]

    # Set or detect name
    if "user_name" not in session:
        session["user_name"] = None

    if not session["user_name"]:
        lowered = user_input.lower()
        if "my name is" in lowered:
            session["user_name"] = user_input.split("my name is")[-1].strip().split()[0].capitalize()
        elif "i am" in lowered or "i'm" in lowered:
            session["user_name"] = user_input.split()[-1].capitalize()

    # Build prompt context
    name_context = (
        f"The user's name is {session['user_name']}."
        if session['user_name']
        else "The user has not shared their name yet. Ask them politely before continuing."
    )

    # Create or fetch chat object for this user
    if session_id not in chat_sessions:
        # Inject prompt and name
        full_prompt = f"{system_prompt}\n{name_context}"
        chat_sessions[session_id] = model.start_chat(history=[{"role": "model", "parts": full_prompt}])

    chat = chat_sessions[session_id]

    try:
        response = chat.send_message(user_input)
        return jsonify({"reply": response.text})
    except Exception as e:
        return jsonify({"reply": f"Error: {str(e)}"})


# ✅ Reset route to clear chat
@app.route('/reset', methods=['GET'])
def reset():
    session_id = session.get("session_id")
    if session_id in chat_sessions:
        del chat_sessions[session_id]
    session.clear()
    return jsonify({"reply": "Chat has been reset. How can I help you today?"})

# ✅ Who am I route (for greeting)
@app.route('/whoami')
def whoami():
    return jsonify({"name": session.get("user_name")})

if __name__ == '__main__':
    app.run(debug=True)



