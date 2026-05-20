#!/usr/bin/env python3
"""Schedule an Instagram post for future publication via Meta Graph API."""

import argparse
import json
import os
import sys
from datetime import datetime, timezone, timedelta
import requests


def schedule_post(image_url: str, caption: str, publish_at: datetime,
                  user_id: str | None = None,
                  token: str | None = None) -> dict:
    user_id = user_id or os.environ.get("INSTAGRAM_USER_ID")
    token = token or os.environ.get("INSTAGRAM_TOKEN")
    if not user_id or not token:
        raise ValueError("INSTAGRAM_USER_ID and INSTAGRAM_TOKEN must be set")

    now = datetime.now(timezone.utc)
    if publish_at.tzinfo is None:
        publish_at = publish_at.replace(tzinfo=timezone.utc)
    publish_at_utc = publish_at.astimezone(timezone.utc)

    min_time = now + timedelta(minutes=10)
    max_time = now + timedelta(days=75)
    if publish_at_utc < min_time:
        raise ValueError("Scheduled time must be at least 10 minutes from now")
    if publish_at_utc > max_time:
        raise ValueError("Scheduled time must be within 75 days from now")

    ts = int(publish_at_utc.timestamp())
    base = "https://graph.facebook.com/v19.0"

    print(f"  Creating media container (scheduled for {publish_at_utc.isoformat()})...", file=sys.stderr)
    r = requests.post(f"{base}/{user_id}/media", data={
        "image_url": image_url,
        "caption": caption,
        "published": "false",
        "scheduled_publish_time": str(ts),
        "access_token": token,
    }, timeout=30)
    r.raise_for_status()
    container_id = r.json()["id"]

    r2 = requests.post(f"{base}/{user_id}/media_publish", data={
        "creation_id": container_id,
        "access_token": token,
    }, timeout=30)
    r2.raise_for_status()
    return {**r2.json(), "scheduled_for": publish_at_utc.isoformat()}


def main():
    parser = argparse.ArgumentParser(description="Schedule an Instagram post")
    parser.add_argument("image_url", help="Public HTTPS URL of the image")
    parser.add_argument("caption", help="Caption text (supports #hashtags @mentions)")
    parser.add_argument("publish_at", help="ISO 8601 datetime, e.g. 2025-12-31T18:00:00 (UTC assumed if no tz)")
    parser.add_argument("--user-id", help="Instagram Business User ID (or set INSTAGRAM_USER_ID)")
    parser.add_argument("--token", help="Access token (or set INSTAGRAM_TOKEN)")
    args = parser.parse_args()

    publish_at = datetime.fromisoformat(args.publish_at)
    result = schedule_post(args.image_url, args.caption, publish_at, args.user_id, args.token)
    print(json.dumps(result, indent=2))
    print(f"\n✓ Scheduled! Post ID: {result.get('id')} — publishes at {result.get('scheduled_for')}", file=sys.stderr)


if __name__ == "__main__":
    main()
