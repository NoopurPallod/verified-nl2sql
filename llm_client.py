"""
Single shared client wrapper so sql_generator.py and verifier.py don't need
provider-specific code duplicated everywhere. Supports Anthropic, Groq
(OpenAI-compatible), and Gemini.
"""
from config import PROVIDER, ANTHROPIC_API_KEY, GROQ_API_KEY, GEMINI_API_KEY, MODEL_NAME

if PROVIDER == "anthropic":
    import anthropic
    _client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

    def call_llm(system_prompt: str, user_prompt: str, max_tokens: int = 500) -> str:
        response = _client.messages.create(
            model=MODEL_NAME,
            max_tokens=max_tokens,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        )
        return response.content[0].text.strip()

elif PROVIDER == "groq":
    from openai import OpenAI
    _client = OpenAI(api_key=GROQ_API_KEY, base_url="https://api.groq.com/openai/v1")

    def call_llm(system_prompt: str, user_prompt: str, max_tokens: int = 500) -> str:
        response = _client.chat.completions.create(
            model=MODEL_NAME,
            max_tokens=max_tokens,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        return response.choices[0].message.content.strip()

elif PROVIDER == "gemini":
    import google.generativeai as genai
    genai.configure(api_key=GEMINI_API_KEY)

    def call_llm(system_prompt: str, user_prompt: str, max_tokens: int = 500) -> str:
        model = genai.GenerativeModel(
            model_name=MODEL_NAME,
            system_instruction=system_prompt,
        )
        response = model.generate_content(
            user_prompt,
            generation_config=genai.types.GenerationConfig(max_output_tokens=max_tokens),
        )
        return response.text.strip()

else:
    raise RuntimeError(f"Unsupported PROVIDER: {PROVIDER}")
