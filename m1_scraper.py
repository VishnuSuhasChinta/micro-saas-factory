"""
M1 — YouTube Comment Scraper Agent
Searches YouTube for niche videos, pulls comments, filters for pain signals.
Output: {OUTPUT_DIR}/m1_raw_comments.json
"""
import json
import os
import sys
from datetime import datetime, timezone

from googleapiclient.discovery import build

from config import (
    YOUTUBE_API_KEY,
    OUTPUT_DIR,
    SEARCH_QUERIES,
    MAX_VIDEOS_PER_QUERY,
    MAX_COMMENTS_PER_VIDEO,
    PAIN_KEYWORDS,
)


def get_youtube_client():
    if not YOUTUBE_API_KEY:
        print("ERROR: YOUTUBE_API_KEY not set in .env")
        sys.exit(1)
    return build("youtube", "v3", developerKey=YOUTUBE_API_KEY)


def search_videos(yt, query, max_results):
    """Search YouTube for videos matching a query. Cost: 100 units/call."""
    resp = yt.search().list(
        q=query,
        part="snippet",
        type="video",
        maxResults=max_results,
        order="relevance",
    ).execute()

    videos = []
    for item in resp.get("items", []):
        videos.append({
            "video_id": item["id"]["videoId"],
            "title": item["snippet"]["title"],
            "channel": item["snippet"]["channelTitle"],
        })
    return videos


def get_comments(yt, video_id, max_comments):
    """Fetch top-level comment threads for a video. Cost: 1 unit/call."""
    comments = []
    request = yt.commentThreads().list(
        part="snippet",
        videoId=video_id,
        maxResults=min(max_comments, 100),
        order="relevance",
        textFormat="plainText",
    )

    while request and len(comments) < max_comments:
        try:
            resp = request.execute()
        except Exception as e:
            # Comments disabled or other API error — skip
            print(f"  ⚠ Skipping video {video_id}: {e}")
            return comments

        for item in resp.get("items", []):
            snippet = item["snippet"]["topLevelComment"]["snippet"]
            comments.append({
                "author": snippet["authorDisplayName"],
                "text": snippet["textDisplay"],
                "likes": snippet["likeCount"],
                "published": snippet["publishedAt"],
            })

        request = yt.commentThreads().list_next(request, resp)

    return comments[:max_comments]


def has_pain_signal(text):
    """Check if a comment contains any pain-point keyword."""
    lower = text.lower()
    return any(kw in lower for kw in PAIN_KEYWORDS)


def run():
    yt = get_youtube_client()
    all_results = []
    total_comments = 0
    total_pain = 0
    total_videos = 0

    for query in SEARCH_QUERIES:
        print(f"\n🔍 Searching: \"{query}\"")
        videos = search_videos(yt, query, MAX_VIDEOS_PER_QUERY)
        total_videos += len(videos)
        print(f"   Found {len(videos)} videos")

        for vid in videos:
            print(f"   📹 {vid['title'][:60]}...")
            comments = get_comments(yt, vid["video_id"], MAX_COMMENTS_PER_VIDEO)
            pain_comments = [c for c in comments if has_pain_signal(c["text"])]

            total_comments += len(comments)
            total_pain += len(pain_comments)

            if pain_comments:
                all_results.append({
                    "query": query,
                    "video_id": vid["video_id"],
                    "video_title": vid["title"],
                    "channel": vid["channel"],
                    "total_comments": len(comments),
                    "pain_comments": pain_comments,
                })

    # ── Save output ──
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    out_path = os.path.join(OUTPUT_DIR, "m1_raw_comments.json")

    output = {
        "scraped_at": datetime.now(timezone.utc).isoformat(),
        "queries": SEARCH_QUERIES,
        "stats": {
            "videos_scanned": total_videos,
            "total_comments": total_comments,
            "pain_comments": total_pain,
        },
        "results": all_results,
    }

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"\n✅ Done! {total_pain} pain-signal comments from {total_comments} total across {total_videos} videos.")
    print(f"   Saved to: {out_path}")


if __name__ == "__main__":
    run()
