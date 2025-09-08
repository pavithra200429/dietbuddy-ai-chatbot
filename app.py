import os
import time
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, session
from google import genai
from google.genai import types
from datetime import datetime

# Flask setup
app = Flask(__name__)
app.secret_key = "your-secret-key"  # Needed for session storage

# Load API key
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# System instruction
system_instruction = (
    "You are DietBuddy, a friendly nutrition assistant. "
    "Ask clarifying questions and keep answers concise (<=120 words)."
)

# Home route
@app.route("/", methods=["GET", "POST"])
def chat():
    # Initialize session state
    if "chats" not in session:
        session["chats"] = {"Chat 1": []}
        session["current"] = "Chat 1"

    chats = session["chats"]
    current_chat = session["current"]
    messages = chats[current_chat]

    typing = False  # flag for typing indicator

    if request.method == "POST":
        # New chat
        if "new_chat" in request.form:
            new_name = f"Chat {len(chats) + 1}"
            chats[new_name] = []
            session["current"] = new_name
            session.modified = True
            return redirect(url_for("chat"))

        # Switch chat
        if "switch" in request.form:
            session["current"] = request.form["switch"]
            session.modified = True
            return redirect(url_for("chat"))

        # Send message
        user_message = request.form.get("message", "").strip()
        if user_message:
            # Save user msg
            timestamp = datetime.now().strftime("%H:%M")
            messages.append({"role": "user", "text": user_message, "time": timestamp})
            chats[current_chat] = messages
            session["chats"] = chats
            session.modified = True

            # Show typing indicator on reload
            typing = True
            session["typing_msg"] = user_message
            return redirect(url_for("chat"))

    # If typing indicator flag exists, simulate delay and get response
    if "typing_msg" in session:
        typing_message = session.pop("typing_msg")
        time.sleep(1)  # simulate bot typing

        # Send to Gemini
        chat_session = client.chats.create(
            model="gemini-2.5-flash",
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.6,
            ),
            history=[],
        )
        resp = chat_session.send_message(typing_message)

        # Save bot reply
        bot_msg = {
            "role": "bot",
            "text": resp.text,
            "time": datetime.now().strftime("%H:%M"),
        }
        messages.append(bot_msg)
        chats[current_chat] = messages
        session["chats"] = chats
        session.modified = True

        return redirect(url_for("chat"))

    return render_template(
        "chat.html",
        history=chats.keys(),
        current=current_chat,
        messages=messages,
        typing=typing,
    )


if __name__ == "__main__":
    app.run(debug=True)
