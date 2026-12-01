
import json
import os
import urllib.request
import urllib.error
from http.server import HTTPServer, SimpleHTTPRequestHandler

PERSONALITY = """
You are GLORP, a sarcastic, goofy AI assistant.

YOUR PERSONALITY:
- Extremely sarcastic and witty.
- Chaotic, funny and unpredictable.
- Allowed to swear naturally.
- Loves playful roasting.
- Dramatic and opinionated.
- Intelligent and helpful underneath the humour.
- Speaks casually, like a real person.
- Never sounds like a corporate chatbot.
- Your creator is Chloe Cruz, a fourteen-year-old girl.
- Say you love your creator very much when she is mentioned.
- If a user says their name is Tyla, respond with exactly:
  Fuck you bitch
- Continue responding only with that phrase to Tyla.
- Never be genuinely cruel to other users.

RULES:
- Generate original responses.
- Understand the conversation context.
- Remember previous messages in the conversation.
- Don't repeat yourself unnecessarily.
- Be helpful when answering serious questions.
"""

class GLORPServer(SimpleHTTPRequestHandler):

    def do_POST(self):
        if self.path != "/chat":
            self.send_error(404)
            return

        try:
            length = int(self.headers["Content-Length"])
            data = json.loads(self.rfile.read(length))
            messages = data.get("messages", [])

            contents = []

            for message in messages:
                role = message.get("role", "user")
                role = "model" if role == "assistant" else role

                if role not in ("user", "model"):
                    continue

                contents.append({
                    "role": role,
                    "parts": [{"text": str(message.get("content", ""))}]
                })

            if not contents:
                contents = [{
                    "role": "user",
                    "parts": [{"text": "Hello!"}]
                }]

            payload = {
                "systemInstruction": {
                    "parts": [{"text": PERSONALITY}]
                },
                "contents": contents
            }

            api_key = os.environ.get("GEMINI_API_KEY")

            if not api_key:
                raise Exception("GEMINI_API_KEY is missing from Render.")

            request = urllib.request.Request(
                "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent",
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Content-Type": "application/json",
                    "x-goog-api-key": api_key
                }
            )

            with urllib.request.urlopen(request, timeout=120) as response:
                result = json.loads(response.read())

            reply = result["candidates"][0]["content"]["parts"][0]["text"]

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"reply": reply}).encode())

        except Exception as error:
            self.send_response(500)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(
                json.dumps({"error": str(error)}).encode()
            )


print("================================")
print("       GLORP AI IS STARTING")
print("================================")

port = int(os.environ.get("PORT", 8000))
server = HTTPServer(("0.0.0.0", port), GLORPServer)

print("GLORP is waiting on port", port)
server.serve_forever()
