"""
M2 — Pain Point Extractor Agent (via OpenCode CLI)
Calls OpenCode to read M1 comments and write M2 pain points JSON.
"""
import json
import os
import subprocess
import sys

from config import M1_OUTPUT_FILE, M2_OUTPUT_FILE, OUTPUT_DIR

OPENCODE_CWD = os.path.expanduser("~")


def run():
    if not os.path.exists(M1_OUTPUT_FILE):
        print(f"ERROR: {M1_OUTPUT_FILE} not found. Run m1_scraper.py first.")
        sys.exit(1)

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    prompt = (
        f'Analyse {M1_OUTPUT_FILE} and extract pain points in JSON format. '
        f'Extract top 10 distinct SOFTWARE/SaaS pain points, group similar ones, '
        f'rank by frequency and intensity. '
        f'Create a new file at {M2_OUTPUT_FILE}'
    )

    print(f"Running: opencode run \"{prompt}\"")

    # Let opencode print directly to console — no capture needed
    subprocess.run(
        f'opencode run "{prompt}"',
        shell=True,
        cwd=OPENCODE_CWD,
        timeout=300,
    )

    # Check result
    if os.path.exists(M2_OUTPUT_FILE):
        with open(M2_OUTPUT_FILE, "r", encoding="utf-8") as f:
            parsed = json.loads(f.read())
        count = len(parsed.get("pain_points", []))
        print(f"\nDone — {count} pain points saved to {M2_OUTPUT_FILE}")
    else:
        print(f"\nOpenCode did not create {M2_OUTPUT_FILE}.")


if __name__ == "__main__":
    run()
