# Assignment 3: One Idea, Three Posts

Agentic AI Developer course, Week 3.

A Python command line tool that turns one idea and a tone into three
ready-to-post drafts for LinkedIn, X and Instagram. The result is structured
JSON with the fields `linkedin`, `x` and `instagram`. Each draft is checked
in code before it is accepted, and the X draft must be under 280 characters.

See AGENTS.md for the model, the full prompt and more detail.

## Setup

1. Install [uv](https://docs.astral.sh/uv/), then clone the repo:

       git clone https://github.com/YOUR-USERNAME/a3-one-idea-three-posts.git
       cd a3-one-idea-three-posts
       uv sync

2. Copy `.env.example` to `.env` and set:
   - GROQ_API_KEY: your Groq key
   - GROQ_MODEL: for example openai/gpt-oss-20b

`.env` is in `.gitignore` and is never committed.

## Run

    uv run posts.py "your idea" "your tone"

Logs and errors go to standard error. Only the JSON goes to standard output.

## Example run

Input idea: "I just built my first tool that calls two AI APIs and tracks
what each call costs". Tone: "humble and enthusiastic".

![A full run: the command, the logs and the three drafts](screenshots/run1.png)

The log shows the attempt number and the length of the X draft. The JSON
below it has the three fields.

## Output format

    {
      "linkedin": "...",
      "x": "...",
      "instagram": "..."
    }

## The length check fails loudly

The X draft must be under 280 characters. This is checked in code
(`schema.py`), because models miscount characters. To prove the check works,
I temporarily set the limit to 20. The first attempt produced a draft that
was too long, the validation error was sent back to the model, and the second
attempt returned a short enough draft:

![Length check:](screenshots/length_check_retry.png)

If a draft still fails after 3 attempts, the tool prints a FAILED message
and exits with code 1. I set the limit back to 280 afterwards.

## One full run, from input to the three drafts

Command, logs and the three drafts for one idea and tone:

![One full run: input command, logs and the three drafts](screenshots/one_full_run.png)

The log line "X draft length" shows that the X draft is under 280 characters.
The JSON below it contains the `linkedin`, `x` and `instagram` fields.

## Checks per platform

Platform |           What is enforced in code              | What the prompt asks for 

LinkedIn | At least 2 paragraphs separated by a blank line | Professional voice, 2 to 4 short paragraphs 
X        | Fewer than 280 characters                       | One short post, aim for about 200 
Instagram | At least 3 hashtags                            | Friendly caption, hook line, 5 to 8 hashtags at the end 

## Three test runs

Run |                            Idea                            | Tone                  | Output file 

1   | A free one-hour workshop on speeding up WordPress websites | playful and confident | outputs/run1.json 
2   | Why every small business should back up its data every week | serious and practical | outputs/run2.json 
3   | I just built my first tool that calls two AI APIs and tracks what each call costs | humble and enthusiastic | outputs/run3.json 

## Files

- posts.py: the command line tool, the API call and the retry loop
- schema.py: the Pydantic model `Posts` and the platform checks
- prompts/posts.txt: the prompt (role, task, format)
- AGENTS.md: what it does, the model, how to run it, the prompt
- outputs/: JSON from the three runs
- screenshots/: screenshots of a full run and the length check

## Model

Groq, openai/gpt-oss-20b, in JSON mode. The assignment used Gemini in the
brief, but its free tier was not available for my account, so I used Groq.

## Known limits

- Length is counted in Python characters. X counts some characters (such as
  links and emoji) differently, so the prompt asks for about 200 characters
  to leave a safety margin.
- gpt-oss-20b is a reasoning model. The call sets max_completion_tokens=4000
  and reasoning_effort=low, because without that the thinking phase used the
  whole token budget and the JSON was never finished.