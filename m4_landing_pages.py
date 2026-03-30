"""
M4 — Landing Page Generator Agent (via OpenCode CLI)
Calls OpenCode to read an idea from M3 and output M4 landing page JSON.
Then calls builder.js to inject the JSON into the template and deploy.
"""
import json
import os
import subprocess
import sys

from config import M3_OUTPUT_FILE, M4_OUTPUT_FILE, OUTPUT_DIR

OPENCODE_CWD = os.path.expanduser("~")

def run():
    if not os.path.exists(M3_OUTPUT_FILE):
        print(f"ERROR: {M3_OUTPUT_FILE} not found. Run m3_ideator.py first.")
        sys.exit(1)

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # 1. Load ideas
    with open(M3_OUTPUT_FILE, "r", encoding="utf-8") as f:
        try:
            data = json.loads(f.read())
            ideas = data.get("ideas", [])
        except json.JSONDecodeError:
            print(f"ERROR: {M3_OUTPUT_FILE} is not valid JSON.")
            sys.exit(1)

    if not ideas:
        print("ERROR: No ideas found in M3 output.")
        sys.exit(1)

    # 2. Display and select an idea
    print("Available Ideas:")
    for i, idea in enumerate(ideas):
        print(f"  [{i+1}] {idea.get('name', 'Unnamed Idea')}")
        print(f"      Problem: {idea.get('problem', '')[:80]}...")
        print(f"      Solution: {idea.get('solution', '')[:80]}...\n")

    selected_index = -1
    while True:
        try:
            choice = input(f"Enter the index of the idea to build landing page for (1-{len(ideas)}): ")
            selected_index = int(choice) - 1
            if 0 <= selected_index < len(ideas):
                break
            else:
                print("Invalid index.")
        except ValueError:
            print("Please enter a valid number.")

    selected_idea = ideas[selected_index]
    print(f"\n=> Handing over Idea '{selected_idea.get('name')}' to OpenCode...\n")

    # 3. Save selected idea temporarily so OpenCode doesn't have to parse a raw string in CLI
    selected_idea_file = os.path.join(OUTPUT_DIR, "m4_selected_idea.json")
    with open(selected_idea_file, "w", encoding="utf-8") as f:
        json.dump(selected_idea, f, indent=2)

    schema = '''{
  "company_name": "...",
  "hero_tagline": "...",
  "hero_subtext": "...",
  "price_starter": "9",
  "price_pro": "29",
  "price_enterprise": "79",
  "features": [{"title": "...", "desc": "..."}], // Exactly 3 items
  "use_cases": [{"tag1": "...", "tag2": "...", "title": "...", "stat": "...", "desc": "..."}], // Exactly 5 items
  "faqs": [{"q": "...", "a": "..."}], // Exactly 6 items
  "testimonial": {"quote": "...", "author": "...", "role": "..."}
}'''

    # Ensure schema string is clean of newlines if we pass it via CLI, or we save it to a file.
    # We can pass it via CLI as a short instruction:
    prompt = (
        f'Read the selected startup idea from {selected_idea_file}. '
        f'Generate highly persuasive, conversion-optimized landing page copy for this idea. '
        f'Create a new file at {M4_OUTPUT_FILE} containing ONLY valid JSON following this exact schema: {schema}'
    )

    # To avoid Windows CLI length limits and double quotes issues:
    # We write the prompt to a text file and tell OpenCode to read the instructions from it.
    prompt_file = os.path.join(OUTPUT_DIR, "m4_prompt.txt")
    with open(prompt_file, "w", encoding="utf-8") as f:
        f.write(prompt)

    cli_prompt = f'Read instructions from {prompt_file} and execute them.'

    print(f"Running: opencode run \"{cli_prompt}\"")

    subprocess.run(
        f'opencode run "{cli_prompt}"',
        shell=True,
        cwd=OPENCODE_CWD,
        timeout=600,
    )

    # 4. Integrate Builder
    if os.path.exists(M4_OUTPUT_FILE):
        print(f"\n✅ Created {M4_OUTPUT_FILE}.")
        
        builder_script = os.path.join(os.path.dirname(__file__), "landing-page-gen", "builder.js")
        print("\n=> Firing builder.js deployment pipeline...\n")
        
        # We use subprocess.run, it will output straight to the console
        subprocess.run(
            ["node", builder_script, M4_OUTPUT_FILE],
            cwd=os.path.join(os.path.dirname(__file__), "landing-page-gen")
        )

    else:
        print(f"\n❌ OpenCode did not create {M4_OUTPUT_FILE}.")

if __name__ == "__main__":
    run()
