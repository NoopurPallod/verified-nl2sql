import os
from dotenv import load_dotenv

load_dotenv()

# Set PROVIDER to "anthropic", "groq", or "gemini" depending on which key you have.
PROVIDER = os.environ.get("PROVIDER", "gemini")

ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

if PROVIDER == "anthropic":
    MODEL_NAME = "claude-sonnet-5"
    if not ANTHROPIC_API_KEY:
        raise RuntimeError("Set ANTHROPIC_API_KEY in .env when PROVIDER=anthropic.")
elif PROVIDER == "groq":
    MODEL_NAME = "llama-3.3-70b-versatile"
    if not GROQ_API_KEY:
        raise RuntimeError("Set GROQ_API_KEY in .env when PROVIDER=groq. Get one free at console.groq.com/keys")
elif PROVIDER == "gemini":
    MODEL_NAME = "gemini-2.5-flash"  # free tier, 1500 requests/day
    if not GEMINI_API_KEY:
        raise RuntimeError("Set GEMINI_API_KEY in .env when PROVIDER=gemini. Get one free at aistudio.google.com/apikey")
else:
    raise RuntimeError(f"Unknown PROVIDER: {PROVIDER}. Use 'anthropic', 'groq', or 'gemini'.")

MAX_RETRIES = 3
QUERY_TIMEOUT_SECONDS = 5

# Toggle for the verification-on-vs-off comparison experiment.
# Set to False to skip the verifier LLM call entirely and always report "high" confidence --
# this isolates what the verification layer actually contributes to your eval numbers.
ENABLE_VERIFICATION = True