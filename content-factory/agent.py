"""
Autonomous Experimentation Agent (via OpenCode CLI)
Calls OpenCode to read results, update memory/knowledge, and generate new experimental carousels.
It then triggers generate.js to render them.
"""
import json
import os
import subprocess
import sys
from datetime import datetime

import config

OPENCODE_CWD = os.path.expanduser("~")

def load_memory():
    if not os.path.exists(config.MEMORY_FILE):
        return []
    with open(config.MEMORY_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            print(f"ERROR: {config.MEMORY_FILE} contains invalid JSON.")
            return []

def run():
    print("Initializing Autonomous Content Experimentation Engine...")
    
    os.makedirs(config.INPUT_DIR, exist_ok=True)
    os.makedirs(config.OUTPUT_DIR, exist_ok=True)
    
    # 1. Snapshot memory before running
    initial_memory = load_memory()
    initial_len = len(initial_memory)
    
    today_str = datetime.now().strftime("%Y-%m-%d")
    
    # 2. Formulate the prompt for opencode
    # We use explicit paths to ensure opencode knows exactly where to read/write
    prompt = (
        f"You are the autonomous content experimentation agent. "
        f"1. Read the performance metrics in {config.RESULTS_FILE} and update the corresponding entries in {config.MEMORY_FILE} (match by 'id'). "
        f"2. Analyze {config.MEMORY_FILE} and {config.KNOWLEDGE_FILE} to identify the current best-performing 'Champion'. "
        f"3. Generate TWO new carousel ideas for today ({today_str}): "
        f"   - A 'safe' variant: Stick to proven patterns from {config.KNOWLEDGE_FILE}. "
        f"   - An 'experiment' variant: Test exactly ONE mutation (e.g. a controversial hook or a new template). "
        f"4. Save both carousels as JSON files in {config.INPUT_DIR} (following the array format specified in {os.path.join(config.BASE_DIR, 'README.md')}). "
        f"5. Append the two new entries to {config.MEMORY_FILE} with 'metrics': null. Give them a unique id, date, type (safe/experiment), template (from templates/ folder), and input_file (the path of the JSON you just saved). "
        f"6. Write 1-2 new strategic learnings to {config.KNOWLEDGE_FILE} based on the {config.RESULTS_FILE}. "
        f"Please execute this entire workflow autonomously."
    )
    
    print(f"\n[1] Calling opencode to orchestrate the learning & generation cycle...")
    print(f"Prompt length: {len(prompt)} characters")
    
    subprocess.run(
        f'opencode run "{prompt}"',
        shell=True,
        cwd=OPENCODE_CWD,
        timeout=600,
    )
    
    # 3. Check memory after opencode to find what was generated
    print("\n[2] Agent finished execution. Checking memory for new generations...")
    final_memory = load_memory()
    
    if len(final_memory) > initial_len:
        new_entries = final_memory[initial_len:]
        print(f"Detected {len(new_entries)} new entries in {config.MEMORY_FILE}.")
        
        # 4. Trigger rendering for new entries
        for entry in new_entries:
            input_file = entry.get("input_file")
            template = entry.get("template")
            entry_id = entry.get("id", "unknown")
            
            if input_file and template:
                # Resolve input file path if opencode used a relative path
                abs_input = input_file if os.path.isabs(input_file) else os.path.join(config.BASE_DIR, input_file)
                
                print(f"\n-> Rendering '{entry_id}' ({entry.get('type')})")
                print(f"   File: {abs_input}")
                print(f"   Template: {template}")
                
                cmd = f'node generate.js "{abs_input}" -t "{template}"'
                subprocess.run(cmd, shell=True, cwd=config.BASE_DIR)
            else:
                print(f"\n-> Warning: Skipping entry {entry_id} due to missing 'input_file' or 'template'.")
    else:
        print("\nNo new entries detected in memory. The agent might have failed or found nothing to do.")
        
    print("\n[3] Cycle complete. Exiting.")

if __name__ == "__main__":
    run()
