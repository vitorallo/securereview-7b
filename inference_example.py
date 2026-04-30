"""Minimal end-to-end inference example for securereview-7b.

Loads the published 4-bit MLX model and runs a single review on a
vulnerable Python function. See `docs/inference_contract.md` for the
full prompt-format specification.

Usage:
    pip install mlx-lm
    python inference_example.py
"""

from mlx_lm import load, generate

MODEL = "vitorallo/securereview-7b-mlx-4bit"

SYSTEM = (
    "You are a JSON API that performs security code review. "
    "You only output valid JSON. Never output markdown, explanations, "
    "or text outside JSON."
)

USER = """Analyze this function for security vulnerabilities.

Function: get_user
File: app/api/users.py:1-3
Role: ROUTE_HANDLER

Code:
```
def get_user(name):
    return db.execute(f"SELECT * FROM users WHERE name='{name}'")
```

Respond with ONLY a valid JSON object:
{"findings": [{"severity": "HIGH|MEDIUM|LOW", "category": "vulnerability class name", "line": integer, "code": "snippet", "description": "string", "recommendation": "string", "confidence": 0.0-1.0, "cwe_id": "CWE-xxx"}]}

If no vulnerabilities: {"findings": []}
Use standard vulnerability class names for category: SQL Injection, Command Injection, XSS, CSRF, IDOR, Open Redirect, Path Traversal, XXE, Insecure Deserialization, Broken Authentication, Broken Access Control, Security Misconfiguration, Sensitive Data Exposure, Insufficient Logging.
Only report real, exploitable vulnerabilities with specific line numbers."""


def main() -> None:
    model, tokenizer = load(MODEL)

    # Older mlx-lm versions don't read generation_config.json; this
    # ensures the trained stop token is recognised.
    if hasattr(tokenizer, "eos_token_ids") and 151645 not in tokenizer.eos_token_ids:
        tokenizer.eos_token_ids.add(151645)

    prompt = tokenizer.apply_chat_template(
        [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": USER},
        ],
        add_generation_prompt=True,
        tokenize=False,
    )

    print(generate(model, tokenizer, prompt=prompt, max_tokens=512, verbose=False))


if __name__ == "__main__":
    main()
