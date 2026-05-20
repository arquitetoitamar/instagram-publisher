#!/usr/bin/env python3
"""Post a single image to an Instagram Business account via Meta Graph API."""

import argparse
import json
import os
import sys
import requests


def post_image(image_url: str, caption: str,
               user_id: str | None = None,
               token: str | None = None) -> dict:
    user_id = user_id or os.environ.get("INSTAGRAM_USER_ID")
    token = token or os.environ.get("INSTAGRAM_TOKEN")
    if not user_id or not token:
        raise ValueError("INSTAGRAM_USER_ID and INSTAGRAM_TOKEN must be set")

    base = "https://graph.facebook.com/v19.0"

    r = requests.post(f"{base}/{user_id}/media", data={
        "image_url": image_url,
        "caption": caption,
        "access_token": token,
    }, timeout=30)
    r.raise_for_status()
    container_id = r.json()["id"]

    r2 = requests.post(f"{base}/{user_id}/media_publish", data={
        "creation_id": container_id,
        "access_token": token,
    }, timeout=30)
    r2.raise_for_status()
    return r2.json()


def main():
    parser = argparse.ArgumentParser(description="Post image to Instagram")
    parser.add_argument("image_url", help="Public HTTPS URL of the image")
    parser.add_argument("caption", help="Caption text (supports #hashtags @mentions)")
    parser.add_argument("--user-id", help="Instagram Business User ID (or set INSTAGRAM_USER_ID)")
    parser.add_argument("--token", help="Access token (or set INSTAGRAM_TOKEN)")
    args = parser.parse_args()

    result = post_image(args.image_url, args.caption, args.user_id, args.token)
    print(json.dumps(result, indent=2))
    print(f"\n✓ Published! Post ID: {result.get('id')}", file=sys.stderr)


if __name__ == "__main__":
    main()
