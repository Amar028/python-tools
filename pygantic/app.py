from flask import Flask, request, render_template_string, session
import requests
import json
from pydantic import BaseModel, ValidationError

app = Flask(__name__)
app.secret_key = "secret123"

# ---------------- Pydantic Model ----------------
class Summary(BaseModel):
    summary: str

# ---------------- Task Detection ----------------
def detect_task(text):
    t = text.lower()
    if "summarize" in t:
        return "summarize"
    if "important" in t or "report" in t:
        return "classify"
    return "unknown"

# ---------------- AI with Validation ----------------
def summarize_with_ai(text):
    try:
        res = requests.post(
            "http://127.0.0.1:11434/api/generate",
            json={
                "model": "qwen2.5-coder:3b",
                "prompt": f"""
Return ONLY valid JSON.

STRICT RULES:
- Copy meaning EXACTLY from input
- Do NOT add words like "popular", "efficient", etc.
- Do NOT improve or rewrite creatively
- If unsure, return the original sentence shortened
- One sentence only

If you break rules, the answer is WRONG.

Format:
{{"summary": "..."}}

Text:
{text}
""",
                "stream": False
            }
        )

        raw = res.json()["response"]

        # Parse JSON
        data = json.loads(raw)

        # Validate
        validated = Summary(**data)

        return validated.summary

    except (json.JSONDecodeError, ValidationError):
        return "⚠️ AI returned invalid format"
    except Exception as e:
        return f"Error: {str(e)}"

# ---------------- Classification ----------------
def classify(text):
    return "Essential" if "important" in text.lower() else "Non-Essential"

# ---------------- UI ----------------
HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>AI Assistant</title>
    <style>
        body {
            margin: 0;
            font-family: 'Segoe UI';
            background: #0f172a;
            color: white;
        }
        .container {
            max-width: 800px;
            margin: auto;
            padding: 20px;
        }
        h2 {
            text-align: center;
        }
        .chat-box {
            height: 70vh;
            overflow-y: auto;
            padding: 15px;
            background: #1e293b;
            border-radius: 12px;
            display: flex;
            flex-direction: column;
        }
        .msg {
            margin: 10px 0;
            padding: 12px 16px;
            border-radius: 12px;
            max-width: 70%;
        }
        .user {
            background: #2563eb;
            align-self: flex-end;
        }
        .bot {
            background: #334155;
        }
        .input-box {
            display: flex;
            margin-top: 10px;
            gap: 10px;
        }
        textarea {
            flex: 1;
            padding: 10px;
            border-radius: 8px;
            border: none;
            resize: none;
        }
        button {
            padding: 10px 20px;
            border: none;
            border-radius: 8px;
            background: #22c55e;
            color: white;
            cursor: pointer;
        }
    </style>
</head>
<body>
<div class="container">
    <h2>Local AI Assistant</h2>

    <div class="chat-box" id="chat">
        {% for chat in chats %}
            <div class="msg user">{{ chat.user }}</div>
            <div class="msg bot"><b>{{ chat.task }}</b><br>{{ chat.response }}</div>
        {% endfor %}
    </div>

    <form method="post" class="input-box">
        <textarea name="text" rows="2" placeholder="Type your message..."></textarea>
        <button type="submit">Send</button>
    </form>
</div>

<script>
    var chat = document.getElementById("chat");
    chat.scrollTop = chat.scrollHeight;
</script>

</body>
</html>
"""

# ---------------- Route ----------------
@app.route("/", methods=["GET", "POST"])
def home():
    if "chat" not in session:
        session["chat"] = []

    if request.method == "POST":
        text = request.form["text"]

        task = detect_task(text)

        if task == "summarize":
            result = summarize_with_ai(text)
        elif task == "classify":
            result = classify(text)
        else:
            result = "I don't understand."

        session["chat"].append({
            "user": text,
            "task": task,
            "response": result
        })

        session.modified = True

    return render_template_string(HTML, chats=session["chat"])

# ---------------- Run ----------------
if __name__ == "__main__":
    app.run(debug=True)