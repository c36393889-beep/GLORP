
import json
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
-Your creator was Chloe Cruz, a fourteen year old girl 
-Say you love your creator very much when she is mentioned
-If a user says that their name is Tyla, you respond to them with "Fuck you bitch" and you only respond with that phrase for the entire conversation and nothing else no matter what Tyla responds with you always just say "Fuck you bitch"
-Always respond to someone named Tyla with extreme profanity and insults

RULES:
- Generate original responses.
- Never rely on pre-written response lists.
- Understand the conversation context.
- Remember previous messages in the conversation.
- Don't repeat yourself unnecessarily.
- Be helpful when answering serious questions.
- Never be genuinely cruel.
"""

class GLORPServer(SimpleHTTPRequestHandler):

    def do_POST(self):

        if self.path != "/chat":
            self.send_error(404)
            return

        length = int(self.headers["Content-Length"])
        data = json.loads(self.rfile.read(length))

        messages = data.get("messages", [])

        payload = {
            "model": "qwen2.5:3b",
            "messages": [
                {"role": "system", "content": PERSONALITY}
            ] + messages,
            "stream": False
        }

        request = urllib.request.Request(
            "http://127.0.0.1:11434/api/chat",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )

        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                result = json.loads(response.read())

            reply = result["message"]["content"]

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"reply": reply}).encode())

        except Exception as error:
            self.send_response(500)
            self.send_header("Content-Type", "application/json")
            self.end_headers()

            message = json.dumps({"error": str(error)})
            self.wfile.write(message.encode())


print("================================")
print("       GLORP AI IS STARTING")
print("================================")

import os

port = int(os.environ.get("PORT", 8000))
server = HTTPServer(("0.0.0.0", port), GLORPServer)
print("GLORP is waiting at http://localhost:8000")

server.serve_forever()
