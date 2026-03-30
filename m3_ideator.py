"""
M3 — Idea Generator Agent (via OpenCode CLI)
Calls OpenCode to read M2 pain points and output M3 startup ideas JSON.
"""
import json
import os
import subprocess
import sys

from config import M2_OUTPUT_FILE, M3_OUTPUT_FILE, OUTPUT_DIR

OPENCODE_CWD = os.path.expanduser("~")


def run():
    if not os.path.exists(M2_OUTPUT_FILE):
        print(f"ERROR: {M2_OUTPUT_FILE} not found. Run m2_extractor.py first.")
        sys.exit(1)

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    prompt = (
        f'Analyse the extracted pain points in {M2_OUTPUT_FILE}. '
        f'Pick the top 1 or 2 pain point clusters. '
        f'Generate exactly 3 MicroSaaS startup ideas to solve these problems. '
        f'Each idea MUST have: problem, solution, target_user, monetization_model, why_this_wins. '
        f'Create a new file at {M3_OUTPUT_FILE} in JSON format structured as: '
        f'{{"ideas": [{{"name": "...", "problem": "...", "solution": "...", "target_user": "...", "monetization_model": "...", "why_this_wins": "..."}}]}}'
    )

    print(f"Running: opencode run \"{prompt}\"")

    # Let opencode print directly to console
    subprocess.run(
        f'opencode run "{prompt}"',
        shell=True,
        cwd=OPENCODE_CWD,
        timeout=300,
    )

    # Check result
    if os.path.exists(M3_OUTPUT_FILE):
        with open(M3_OUTPUT_FILE, "r", encoding="utf-8") as f:
            try:
                parsed = json.loads(f.read())
                count = len(parsed.get("ideas", []))
                print(f"\nDone — {count} startup ideas saved to {M3_OUTPUT_FILE}")
            except json.JSONDecodeError:
                print(f"\nCreated {M3_OUTPUT_FILE} but it's not valid JSON.")
    else:
        print(f"\nOpenCode did not create {M3_OUTPUT_FILE}.")


if __name__ == "__main__":
    run()
