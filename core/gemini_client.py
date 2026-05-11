import google.generativeai as genai
import time
import yaml

with open("config.yaml", "r") as f:
    CONFIG = yaml.safe_load(f)

genai.configure(api_key=CONFIG["gemini_api_key"])

MODEL_NAME = CONFIG.get("default_model", "gemini-1.5-flash")
MAX_RETRIES = CONFIG.get("max_retries", 3)
TEMPERATURE = CONFIG.get("temperature", 0.2)


model = genai.GenerativeModel(
    MODEL_NAME,
    generation_config={
        "temperature": TEMPERATURE,
        "top_p": 0.9,
        "max_output_tokens": 2048,
    }
)


def generate_solution(prompt: str) -> str:
    """
    Calls Gemini with retries + safety checks.
    Returns raw text (still needs cleaning).
    """

    last_error = None

    for attempt in range(MAX_RETRIES):
        try:
            response = model.generate_content(prompt)

            if not response or not response.text:
                raise ValueError("Empty response from model")

            return response.text

        except Exception as e:
            last_error = e
            wait = 2 ** attempt
            print(f"[Gemini ERROR] Attempt {attempt+1}: {e} (retrying in {wait}s)")
            time.sleep(wait)

    raise RuntimeError(f"Gemini failed after {MAX_RETRIES} attempts: {last_error}")