# securereview-7b

A QLoRA fine-tune of [`Qwen2.5-Coder-7B-Instruct`](https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct)
for function-level security code review. Takes a code function as
input, returns structured JSON vulnerability findings. Runs on a
MacBook.

Model weights: [`vitorallo/securereview-7b-mlx-4bit`](https://huggingface.co/vitorallo/securereview-7b-mlx-4bit)
on Hugging Face.

## Evaluation

### In-distribution (test split)

200-example held-out test slice, zero overlap with training:

| Metric               | base   | securereview-7b |
|----------------------|-------:|----------------:|
| F1                   | 14.3%  | **44.2%**       |
| Precision            | 13.9%  | **45.7%**       |
| Recall               | 14.7%  | **42.9%**       |
| False positive rate  | 70.3%  | **2.6%**        |
| JSON parse rate      | 95.5%  | **96.0%**       |

Per-language recall: JavaScript 68%, Ruby 58%, Python 50%, Java 44%,
C# 43%, TypeScript 35%, C++ 31%, Go 13%, Rust 0%.

### Out-of-distribution (real vulnerable apps)

33 unique vulnerable functions extracted from 8 deliberately
vulnerable open-source apps (DVNA, NodeGoat, pygoat, crAPI, DSVW,
WebGoat, RailsGoat, Juice Shop):

**Recall: 88% (29 / 33)**

Per-class breakdown:

| Category                  | Recall      |
|---------------------------|-------------|
| Command Injection         | 3 / 3       |
| SSRF                      | 2 / 2       |
| Path Traversal            | 2 / 2       |
| Broken Access Control     | 5 / 5       |
| Broken Authentication     | 1 / 1       |
| Code Injection            | 1 / 1       |
| Open Redirect             | 1 / 1       |
| Insecure Deserialization  | 1 / 1       |
| IDOR                      | 5 / 7       |
| SQL Injection             | 5 / 6       |

The in-distribution F1 is deliberately conservative. An earlier
checkpoint scored higher on the test split (61% F1) but collapsed on
real vulnerable apps. The released model uses a lighter adapter
(rank 8, 1 epoch) to preserve the base model's reasoning, trading
in-distribution headline numbers for genuine generalisation.

## Training data

| Source             | Records | Notes                                                  |
|--------------------|--------:|--------------------------------------------------------|
| `cvefixes`         |   7,846 | Real vulnerable functions from CVEFixes v1.0.8 (Zenodo) |
| `synthetic`        |   2,728 | LLM-generated vulnerable / fixed pairs                  |
| `tool_use`         |   2,700 | Multi-turn tool-use examples                            |
| `synthetic_logic`  |     552 | LLM-generated logic-intent examples                     |
| `claude_rules`     |     537 | Parsed from [TikiTribe/claude-secure-coding-rules](https://github.com/TikiTribe/claude-secure-coding-rules) |
| `investigation`    |     500 | Investigation-mode examples                             |
| `clean`            |     224 | Clean-code negatives                                    |
| `clean_v2`         |     150 | Additional clean-code negatives                         |
| `vulnapp_v2`       |     119 | Real vulnerable functions from public app sources       |
| `safe_logic`       |      80 | Clean code with correct authorization patterns          |
| **Total**          |  13,429 | 9 languages, 80/10/10 stratified split                  |

### Credits

- [`Qwen2.5-Coder-7B-Instruct`](https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct) — base model.
- [CVEFixes v1.0.8](https://zenodo.org/records/10975439) — real CVE before/after function pairs.
- [TikiTribe/claude-secure-coding-rules](https://github.com/TikiTribe/claude-secure-coding-rules) — community-maintained security rule corpus.
- Vulnerable apps: [DVNA](https://github.com/appsecco/dvna), [NodeGoat](https://github.com/OWASP/NodeGoat), [pygoat](https://github.com/adeyosemanputra/pygoat), [crAPI](https://github.com/OWASP/crAPI), [DSVW](https://github.com/stamparm/DSVW), [WebGoat](https://github.com/WebGoat/WebGoat), [RailsGoat](https://github.com/OWASP/railsgoat), [Juice Shop](https://github.com/juice-shop/juice-shop).

## Using the model

The model expects a specific prompt format. The full contract is in
[`docs/inference_contract.md`](docs/inference_contract.md).

### Quick start

```python
from mlx_lm import load
model, tokenizer = load("vitorallo/securereview-7b-mlx-4bit")
```

Or download explicitly:

```bash
uvx hf download vitorallo/securereview-7b-mlx-4bit \
    --local-dir ./securereview-7b-mlx-4bit
```

A minimal end-to-end example is in [`inference_example.py`](inference_example.py).

## Limitations

- **Single-function scope.** One function per request. Cross-file
  vulnerabilities are out of scope.
- **Context ceiling.** `max_seq_length` during training was 4,096
  tokens. Functions over ~1,200 lines will be truncated.
- **Detection only, not remediation.** The `recommendation` field
  produces short pointers, not patches.
- **Language coverage uneven.** JavaScript and Ruby strongest; Go and
  Rust weakest due to smaller training populations.
- **Not a replacement for static analysis.** This is a semantic
  reviewer that complements syntactic tools (Semgrep, CodeQL, Bandit).
  Human review is still required.

## Citation

```
@misc{securereview-7b-2026,
  author = {Vito Rallo},
  title  = {securereview-7b: a 7B fine-tune for structured security code review},
  year   = {2026},
  url    = {https://huggingface.co/vitorallo/securereview-7b-mlx-4bit}
}
```

## License

Apache-2.0. The base model (Qwen2.5-Coder-7B-Instruct) is released
under its own license — see the
[Qwen model card](https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct).
