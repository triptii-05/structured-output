# Structured output

Turns a support message into validated, typed data.

## Run
    pip install -r requirements.txt
    export GEMINI_API_KEY="your-key"      # PowerShell: $env:GEMINI_API_KEY="your-key"
    python main.py "My app crashes when I log in"
    python demo_repair.py                 # no key needed

## How it works
- Schema: a Pydantic model, `Ticket`.
- Validation: strict types, allowed values, no extra fields.
- Repair: the errors are sent back to the model, up to 3 attempts.

## Decisions
- If every attempt fails, the script raises an error instead of returning bad data.
- API errors (bad key, no network, rate limit) are not caught; they stop the script.
