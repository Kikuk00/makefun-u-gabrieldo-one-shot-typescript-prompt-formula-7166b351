"""One-Shot TypeScript Prompt Formula.

Writes a reusable prompt formula to /output/entry.txt (or
MAKEFUN_OUTPUT_DIR/entry.txt): a paste-ready brief a developer hands to an
AI coding agent to ship a clean, zero-bug TypeScript app in one pass.

The formula sets the agent's role, names strict typing, error handling,
tests and a clean build/lint gate as non-negotiable, gives a verify loop
with the proof to show before calling the app shipped, and stays reusable
across projects through [APP], [FEATURES] and [STACK] placeholders.

Deterministic, stdlib only, no network, no randomness, no file reads.
"""

import hashlib
import os
import sys

LINE = (
    "ROLE: You are a senior TypeScript engineer shipping [APP] in one pass. "
    "RULES (non-negotiable): strict mode on; no `any`, no `as` casts, no "
    "`// @ts-ignore`; every function fully typed; every error handled with "
    "a Result type or try/catch plus a user-facing message; no TODOs, no "
    "stubs, no placeholder data. BUILD: implement [FEATURES] with [STACK] "
    "in src/, one small module per concern, pure functions where possible. "
    "VERIFY before calling it shipped: 1) `npm run build` clean, 2) `npm "
    "run lint` zero errors, 3) `npm test` covering every new branch "
    "including error paths, 4) run the app end to end and paste the exact "
    "output. PROOF: end with a checklist \u2014 build log, lint log, test "
    "count, and the single command that reproduces the run. If any check "
    "fails, fix the code and re-run the whole loop; never weaken a rule to "
    "make it pass."
)

MIN_CHARS = 1
MAX_CHARS = 1000
EXPECTED_SENTENCES = 6
REQUIRED_PLACEHOLDERS = ("[APP]", "[FEATURES]", "[STACK]")
REQUIRED_VERIFY_STEPS = (
    "`npm run build`",
    "`npm run lint`",
    "`npm test`",
    "end to end",
)


def validate(text: str) -> None:
    """Validate entry text against the competition gate."""
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        raise ValueError(
            f"char count {len(text)} outside gate {MIN_CHARS}-{MAX_CHARS}"
        )
    if not text.strip():
        raise ValueError("entry is only whitespace")
    if text != text.strip() + "\n":
        raise ValueError("entry must have no leading/trailing whitespace "
                         "except a single trailing newline")
    if not text.endswith("\n") or text.endswith("\n\n"):
        raise ValueError("entry must end with exactly one trailing newline")
    if any(ord(ch) < 32 and ch != "\n" for ch in text):
        raise ValueError("entry contains a control character other than newline")
    sentences = [s for s in text.strip().split(".") if s.strip()]
    if len(sentences) != EXPECTED_SENTENCES:
        raise ValueError(
            f"expected {EXPECTED_SENTENCES} sentences, found {len(sentences)}"
        )
    for placeholder in REQUIRED_PLACEHOLDERS:
        if placeholder not in text:
            raise ValueError(f"entry missing reusable placeholder {placeholder}")
    for step in REQUIRED_VERIFY_STEPS:
        if step not in text:
            raise ValueError(f"entry missing verify step {step!r}")


def main() -> int:
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    text = LINE + "\n"
    validate(text)
    path = os.path.join(output_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    with open(path, "r", encoding="utf-8") as f:
        written = f.read()
    validate(written)
    if written != text:
        raise ValueError("re-read entry does not match expected text")
    digest = hashlib.sha256(written.encode("utf-8")).hexdigest()
    print(f"wrote {path}: {len(written)} chars, sha256 {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
