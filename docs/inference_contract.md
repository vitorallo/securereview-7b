# Inference contract

The model expects a specific prompt format. Short prose prompts (e.g.
*"Review this code: ..."*) fall back to base-model behaviour and do
not emit JSON.

## System message (verbatim)

```
You are a JSON API that performs security code review. You only output valid JSON. Never output markdown, explanations, or text outside JSON.
```

Set this as the `system` role on every request. No variation.

## User message template

```
Analyze this function for security vulnerabilities.

Function: <function_name>
File: <relative/path.ext:<start_line>-<end_line>>
Role: <ROUTE_HANDLER | DATA_SINK | AUTH_CHECK | MIDDLEWARE | UTILITY | VALIDATOR>
Called by: <comma-separated list of up to 5 caller names>        # optional
Calls: <comma-separated list of up to 5 callee names>             # optional

Security checks:                                                   # optional
<one or more rule-id + rule-text lines>

Code:
```
<the function body verbatim>
```

Respond with ONLY a valid JSON object:
{"findings": [{"severity": "HIGH|MEDIUM|LOW", "category": "vulnerability class name", "line": integer, "code": "snippet", "description": "string", "recommendation": "string", "confidence": 0.0-1.0, "cwe_id": "CWE-xxx"}]}

If no vulnerabilities: {"findings": []}
Use standard vulnerability class names for category: SQL Injection, Command Injection, XSS, CSRF, IDOR, Open Redirect, Path Traversal, XXE, Insecure Deserialization, Broken Authentication, Broken Access Control, Security Misconfiguration, Sensitive Data Exposure, Insufficient Logging.
Only report real, exploitable vulnerabilities with specific line numbers.
```

`Function`, `File`, `Role` are mandatory. `Called by` / `Calls` and
`Security checks` are optional. `Role` must be one of the six values
above; freeform prose in that field degrades output quality.

The `Code` block must use bare triple-backticks (no language tag).

## Stop-token

The model was trained to emit `<|im_end|>` (token id 151645) at the end
of each JSON response. Recent `mlx-lm` (0.20+) and `transformers` reads
`generation_config.json` and registers it automatically. Older loaders
may need a one-line patch:

```python
if hasattr(tokenizer, "eos_token_ids") and 151645 not in tokenizer.eos_token_ids:
    tokenizer.eos_token_ids.add(151645)
```

## Output

A JSON object with a single `findings` array. Each finding has:
`severity`, `category`, `line`, `code`, `description`,
`recommendation`, `confidence`, `cwe_id`. An empty array means no
vulnerabilities detected.

## Don'ts

- Do not use a shorter prompt or a different system message.
- Do not add new fields to the output schema.
- Do not send code over ~4,000 tokens (training `max_seq_length`).
- Do not expect multi-file or cross-function reasoning. Single
  function per request.
