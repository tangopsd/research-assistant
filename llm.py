from datetime import date
from google import genai
from google.genai import types

client = genai.Client(
    http_options=types.HttpOptions(
        timeout=60_000,
        retry_options=types.HttpRetryOptions(attempts=1),
    )
)
MODELS = ["gemini-3.1-flash-lite", "gemini-3.8-flash"]

def ask(prompt):
    prompt = (f"Today is {date.today()}. If sources conflict, trust official "
              "documentation over blogs.\n\n" + prompt)
    for model in MODELS:
        print(f"  calling {model}...", flush=True)
        try:
            return client.models.generate_content(model=model, contents=prompt).text
        except Exception as error:
            print(f"  failed: {error}")
    raise SystemExit("Both models failed. Read the errors above.")