import os

# Base directory of the project
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Data paths
MEMORY_FILE = os.path.join(BASE_DIR, "memory", "memory.json")
KNOWLEDGE_FILE = os.path.join(BASE_DIR, "memory", "knowledge.md")
RESULTS_FILE = os.path.join(BASE_DIR, "results", "results.json")

# Generation paths
INPUT_DIR = os.path.join(BASE_DIR, "input")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
