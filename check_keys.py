import os
from dotenv import load_dotenv
load_dotenv()

key = os.getenv("ANTHROPIC_API_KEY", "")
if key and key != "your_claude_api_key_here":
    print(f"Anthropic key present: True (starts with {key[:10]}...)")
else:
    print("Anthropic key present: False")

for k in ["OPENAI_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY"]:
    v = os.getenv(k, "")
    print(f"{k}: {bool(v and 'your_' not in v)}")
