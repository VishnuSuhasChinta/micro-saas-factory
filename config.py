"""
MicroSaaS Factory — Shared Configuration
"""
import os
from dotenv import load_dotenv

load_dotenv()

# ── YouTube API ──
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")

# ── Output Paths (OUTSIDE the project folder) ──
OUTPUT_DIR = os.getenv("OUTPUT_DIR", r"C:\Users\admin\OUTPUT_MS_factory")
M1_OUTPUT_FILE = os.path.join(OUTPUT_DIR, "m1_raw_comments.json")
M2_OUTPUT_FILE = os.path.join(OUTPUT_DIR, "m2_pain_points.json")
M3_OUTPUT_FILE = os.path.join(OUTPUT_DIR, "m3_ideas.json")
M4_OUTPUT_FILE = os.path.join(OUTPUT_DIR, "m4_page_content.json")

# ── M1 Scraper Settings ──
SEARCH_QUERIES = [
    "best CRM for freelancers and solo founders",
    "alternative to Notion for simple note taking",
    "how to automate invoicing for small business",
    "why is project management software so complicated",
    "best free tool for tracking freelance expenses",
]

MAX_VIDEOS_PER_QUERY = 5       # Videos to pull per search query
MAX_COMMENTS_PER_VIDEO = 100   # Comment threads per video

# Keywords that signal a pain point in a comment
PAIN_KEYWORDS = [
    "i wish", "i need a", "why is", "hate", "broken",
    "too expensive", "hard to use", "annoying", "frustrating",
    "does anyone know", "is there a tool", "looking for a",
    "alternative to", "struggling with", "can't figure out",
    "switched from", "gave up on", "overly complicated",
]
