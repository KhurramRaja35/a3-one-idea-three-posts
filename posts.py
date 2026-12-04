import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq
from pydantic import ValidationError

from schema import Posts, X_LIMIT

load_dotenv()

MAX_ATTEMPTS = 3
PROMPT_FILE = Path(__file__).parent / "prompts" / "posts.txt"


def log(message):
    """Logs go to standard error so standard output stays pure JSON."""
    print(message, file=sys.stderr)


def get_env(name):
    value = os.getenv(name)
    if not value:
        log(f"Missing {name}. Add it to your .env file (see .env.example).")
        sys.exit(1)
    return value


def load_prompt():
    template = PROMPT_FILE.read_text(encoding="utf-8")
    schema = json.dumps(Posts.model_json_schema(), indent=2)
    return template.replace("{schema}", schema)


def clean(text):
    """Remove code fences if the model added them anyway."""
    text = (text or "").strip()
    if text.startswith("```"):
        text = text.strip("`").strip()
        if text.lower().startswith("json"):
            text = text[4:].strip()
    return text


def ask(client, model, messages):
    resp = client.chat.completions.create(
        model=model,
        messages=messages,
        response_format={"type": "json_object"},
        temperature=0.7,
        max_completion_tokens=4000,
        extra_body={"reasoning_effort": "low"},
    )
    return resp.choices[0].message.content


def generate(idea, tone):
    get_env("GROQ_API_KEY")
    model = get_env("GROQ_MODEL")
    client = Groq()

    messages = [
        {"role": "system", "content": load_prompt()},
        {"role": "user",
         "content": f"<idea>\n{idea}\n</idea>\n<tone>\n{tone}\n</tone>"},
    ]

    last_error = ""
    for attempt in range(1, MAX_ATTEMPTS + 1):
        log(f"Attempt {attempt} of {MAX_ATTEMPTS}")
        try:
            reply = clean(ask(client, model, messages))
        except Exception as error:
            log(f"API error: {error}")
            sys.exit(1)

        try:
            return Posts.model_validate_json(reply)
        except ValidationError as error:
            last_error = str(error)
            log(f"Checks failed on attempt {attempt}:\n{last_error}")
            messages.append({"role": "assistant", "content": reply})
            messages.append({
                "role": "user",
                "content": f"Your JSON failed these checks:\n{last_error}\n"
                           "Rewrite and return corrected JSON only.",
            })

    log(f"FAILED after {MAX_ATTEMPTS} attempts: the drafts never passed the checks "
        f"(the X draft must be under {X_LIMIT} characters).")
    log(last_error)
    sys.exit(1)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

    if len(sys.argv) < 3:
        log('Usage: uv run posts.py "your idea" "your tone"')
        sys.exit(1)

    idea, tone = sys.argv[1], sys.argv[2]
    if not idea.strip() or not tone.strip():
        log("Both the idea and the tone must be non-empty.")
        sys.exit(1)

    posts = generate(idea, tone)
    log(f"X draft length: {len(posts.x)} characters (limit: under {X_LIMIT})")
    print(posts.model_dump_json(indent=2))  # the ONLY thing on standard output


if __name__ == "__main__":
    main()