import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import ValidationError

from schema import Extracted

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
MAX_ATTEMPTS = 3


def log(msg):
    print(msg, file=sys.stderr)


def extract(text):
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    config = types.GenerateContentConfig(
        system_instruction=open("prompts/extract.txt", encoding="utf-8").read(),
        response_mime_type="application/json",
        response_schema=Extracted,
        temperature=0,
    )
    contents = [f"<text>{text}</text>"]

    for attempt in range(1, MAX_ATTEMPTS + 1):
        log(f"attempt {attempt}/{MAX_ATTEMPTS}")
        reply = client.models.generate_content(
            model=MODEL, contents=contents, config=config
        ).text or ""
        try:
            return Extracted.model_validate_json(reply)
        except ValidationError as e:
            log(f"validation failed:\n{e}")
            # send the bad reply and the error back so the model can fix it
            contents.append(types.Content(role="model", parts=[types.Part(text=reply)]))
            contents.append(types.Content(role="user", parts=[types.Part(
                text=f"Your JSON failed validation:\n{e}\nReturn corrected JSON only."
            )]))

    log(f"giving up: still invalid after {MAX_ATTEMPTS} attempts")
    sys.exit(1)


def main():
    load_dotenv()
    if len(sys.argv) != 2:
        log('usage: uv run extract.py "your messy text here"')
        sys.exit(2)
    text = sys.argv[1].strip()
    if not text:
        log("error: input text is empty, nothing to extract")
        sys.exit(2)
    if not os.getenv("GEMINI_API_KEY"):
        log("error: GEMINI_API_KEY not set. Copy .env.example to .env and add your key")
        sys.exit(2)

    try:
        result = extract(text)
    except Exception as e:  # network, quota, bad key etc
        log(f"error: API call failed: {e}")
        sys.exit(1)

    print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
