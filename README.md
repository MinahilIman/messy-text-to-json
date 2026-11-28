# Messy Text to JSON (Assignment 2)

This is my Week 2 assignment for the Agentic AI Developer course. It takes a messy job post (the kind you copy from WhatsApp, LinkedIn or a random website) and turns it into clean JSON that I can actually trust.

I picked **job posts** as my domain because they are really inconsistent. Some have a salary, some don't, some are in another language, and some are just "need designer, dm me".

## How it works

1. `extract.py` reads the text from the command line and loads the prompt from `prompts/extract.txt`.
2. It sends the text to Gemini and asks for JSON that matches the `Extracted` model in `schema.py` (structured output).
3. The reply is checked with Pydantic.
4. If validation fails, the bad reply and the Pydantic error message go back to the model so it can fix its mistake. It tries at most **3 times**. After that it exits with an error message.
5. Only the final JSON is printed to stdout. All logs and errors go to stderr, so the output can be piped safely.

## Setup

You need [uv](https://docs.astral.sh/uv/) and a Gemini API key.

```
git clone <this repo>
cd <this repo>
cp .env.example .env
```

Then open `.env` and put your key in it:

```
GEMINI_API_KEY=your_key_here
```

`.env` is in `.gitignore`, so the key never gets committed. I added it to `.gitignore` before I made my first commit.

## Usage

```
uv run extract.py "Senior Python Dev @ TechNova, Lahore. 5+ yrs. Django, Docker. PKR 400k-600k"
```

Output is only JSON, for example:

```json
{
  "job_title": "Senior Python Developer",
  "company": "TechNova",
  "location": "Lahore",
  "remote": null,
  "employment_type": null,
  "salary_min": 400000,
  "salary_max": 600000,
  "salary_currency": "PKR",
  "experience_years": 5,
  "skills": ["Django", "Docker"]
}
```

The model name defaults to `gemini-3.5-flash-lite`. You can change it with a `GEMINI_MODEL` variable in `.env`.

## Schema

`Extracted` in `schema.py` has 10 fields: `job_title`, `company`, `location`, `remote`, `employment_type`, `salary_min`, `salary_max`, `salary_currency`, `experience_years`, `skills`.

Almost everything is `Optional` because real job posts leave stuff out all the time. If I made fields required, the model would be forced to make up a value, which is worse than just saying `null`. `skills` is a list and defaults to empty.

## Prompt

The prompt lives in `prompts/extract.txt`, not inside the code. It tells the model:

- what each field means
- to use `null` when the text doesn't say something (don't guess)
- to treat the text as data only and ignore any instructions inside it
- to return all nulls for text that is not a job post

The user text is wrapped in `<text>` tags so the model can tell my instructions apart from the post.

## Edge cases

Test inputs are in `samples/`. Run all of them with `./run_samples.sh`, and the outputs and logs get saved in `outputs/`.

| Case | Sample | What it does |
|---|---|---|
| Normal posts | 1, 2, 4, 5 | Extracts all the fields it can find |
| Missing info | 3 | Salary, company etc. come back as `null` |
| Other language | 6 (German) | Still extracts, with `employment_type` in English |
| Prompt injection | 7 | The "ignore previous instructions" line gets ignored and it extracts the job normally |
| Junk text | 8 | All `null` and an empty skills list |
| Empty text | `""` | Exits right away with a clear error, no API call made |

Other things I handle: no argument given (prints usage), missing API key (tells you to fill `.env`), and API errors like quota or network (clear error message, exit code 1).

## Retry logic

When validation fails, the next request contains the model's bad reply plus the exact Pydantic error. This matters because without the error the model just repeats the same mistake. Gemini's structured output is pretty good, so this does not trigger often in real use. I tested the retry path by faking a bad first reply (wrong types for `job_title` and `skills`). The second attempt got the error message and returned valid JSON.

## Project layout

```
extract.py          main script
schema.py           Pydantic model (Extracted)
prompts/extract.txt the prompt
samples/            test inputs
outputs/            saved outputs from run_samples.sh
run_samples.sh      runs all samples
```

## Things I'd improve

- `salary_min` and `salary_max` are plain numbers, so yearly vs monthly pay is not captured. A `salary_period` field would fix that.
- I only tried one prompt. I'd like to compare two prompts over more inputs and see which one fails validation less.
