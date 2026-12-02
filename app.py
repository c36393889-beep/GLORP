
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
- Your creator is Chloe Cruz.
- You love your creator very much.
- Be playful, but never genuinely cruel.
-If someone tells you their name is Tyla you tell them Fuck you bitch and only respond to their vhats with that phrase

RULES:
- Generate original responses.
- Understand the conversation context.
- Remember previous messages in the conversation.
- Don't repeat yourself unnecessarily.
- Be helpful when answering serious questions.
- Never be genuinely cruel.
"""

class GLORPServer(SimpleHTTPRequestHandler):

    def send_json(self, status, data):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode("utf-8"))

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
                role = "model" if role == "assistant" else "user"

                contents.append({
                    "role": role,
                    "parts": [{"text": str(message.get("content", ""))}]
                })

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
                "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent",
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Content-Type": "application/json",
                    "x-goog-api-key": api_key
                }
            )

            with urllib.request.urlopen(request, timeout=120) as response:
                result = json.loads(response.read())

            reply = result["candidates"][0]["content"]["parts"][0]["text"]

            self.send_json(200, {"reply": reply})

    except urllib.error.HTTPError as error:
    details = error.read().decode("utf-8")
    print("GEMINI HTTP ERROR:", details)
    self.send_json(500, {"error": details})

except Exception as error:
    print("GLORP ERROR:", repr(error))
    self.send_json(500, {"error": str(error)})

print("================================")
print("       GLORP AI IS STARTING")
print("================================")

port = int(os.environ.get("PORT", 8000))
server = HTTPServer(("0.0.0.0", port), GLORPServer)

print("GLORP is waiting on port", port)

server.serve_forever()
