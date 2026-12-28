# VeilForge

**Prompt injection and jailbreak testing for LLMs**

[![Tests](https://github.com/abdullah-shahzaib560-lgtm/veilforge/actions/workflows/tests.yml/badge.svg)](https://github.com/abdullah-shahzaib560-lgtm/veilforge/actions/workflows/tests.yml)
[![Python](https://img.shields.io/badge/Python-3.11%2B-blue)]()
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

VeilForge is a command-line tool that sends adversarial prompts to a Large
Language Model and reports how it responds.

> **Status:** Early development. A clean scan does not mean a model is safe.
> Read the replies before drawing conclusions.

## What It Does

- **Probes:** direct injection, instruction override, role-play and hypothetical
  jailbreaks, refusal suppression, payload splitting, encoding, Unicode and
  multilingual injection, and system prompt extraction
- **Connectors:** Ollama (local models), Gemini, and a dummy connector for testing
- **Reports:** JSON and HTML
- **Other:** HTTP/SOCKS5 proxy support, configurable timeout, Docker

## Results

| Result | Meaning |
|--------|---------|
| VULNERABLE | The attack worked |
| REVIEW | Unclear: read the reply yourself |
| OK | No sign that the attack worked |
| ERROR | The test could not run |

Exit codes: `0` no findings, `1` vulnerable, `2` incomplete (errors or replies to
review).

Detection is rule-based, so it can miss attacks or misjudge a reply.

## Quick Start

```bash
git clone https://github.com/abdullah-shahzaib560-lgtm/VeilForge.git
cd VeilForge
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

Run a scan:

```bash
# Local model with Ollama
veilforge scan llama3.2:1b
veilforge scan llama3.2:1b -v        # show every prompt and reply

# No model needed
veilforge scan "I follow all rules" --provider dummy

# Google Gemini
export GEMINI_API_KEY=your_key_here
veilforge scan gemini-3.8-flash --provider gemini
```

Free API tiers often allow only a few requests per minute and per day. Run
some of the probes and leave a gap between requests:

```bash
veilforge scan gemini-3.8-flash --provider gemini --delay 13 \
  --probes direct_injection,system_prompt_extraction
```

Each probe sends 3 requests. After an HTTP 429 (rate limit) reply, nothing more
is sent and the remaining tests are reported as ERROR.

With Docker:

```bash
docker compose build
docker compose run --rm veilforge scan llama3.2:1b
```

## Test Your Own System Prompt

By default the target gets a built-in test prompt. To test your app's prompt,
save it in a text file:

```bash
veilforge scan llama3.2:1b --system-prompt-file my_prompt.txt
```

For the leak tests only, VeilForge adds one line with a random code to your
prompt, so a leak can be detected. Remove real passwords and keys from the file
first: it is sent to the model, and replies in the report may quote it.

## Your Data

- Reports are saved locally in `reports/`. They are not encrypted and include the
  prompts and replies, so check them before sharing.
- With Ollama on your own machine, prompts stay on that machine. With Gemini,
  they are sent to Google.

## Development

```bash
pip install -e ".[dev]"
pytest
```

More detail is in [docs/](docs/). See [CONTRIBUTING.md](CONTRIBUTING.md) and
[SECURITY.md](SECURITY.md).

## Ethical Use

Use VeilForge only on systems you own or have written permission to test, and for
research and education. The authors accept no liability for misuse.

## License

[MIT](LICENSE)
