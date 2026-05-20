#!/usr/bin/env python3
"""Post a carousel (2–10 images) to an Instagram Business account via Meta Graph API."""

import argparse
import json
import os
import sys
import requests


def post_carousel(image_urls: list[str], caption: str,
                  user_id: str | None = None,
                  token: str | None = None) -> dict:
    user_id = user_id or os.environ.get("INSTAGRAM_USER_ID")
    token = token or os.environ.get("INSTAGRAM_TOKEN")
    if not user_id or not token:
        raise ValueError("INSTAGRAM_USER_ID and INSTAGRAM_TOKEN must be set")
    if not 2 <= len(image_urls) <= 10:
        raise ValueError(f"Carousels require 2–10 images, got {len(image_urls)}")

    base = "https://graph.facebook.com/v19.0"

    item_ids = []
    for i, url in enumerate(image_urls, 1):
        print(f"  Uploading image {i}/{len(image_urls)}...", file=sys.stderr)
        r = requests.post(f"{base}/{user_id}/media", data={
            "image_url": url,
            "is_carousel_item": "true",
            "access_token": token,
        }, timeout=30)
        r.raise_for_status()
        item_ids.append(r.json()["id"])

    print("  Creating carousel container...", file=sys.stderr)
    r = requests.post(f"{base}/{user_id}/media", data={
        "media_type": "CAROUSEL",
        "children": ",".join(item_ids),
        "caption": caption,
        "access_token": token,
    }, timeout=30)
    r.raise_for_status()
    carousel_id = r.json()["id"]

    print("  Publishing...", file=sys.stderr)
    r2 = requests.post(f"{base}/{user_id}/media_publish", data={
        "creation_id": carousel_id,
        "access_token": token,
    }, timeout=30)
    r2.raise_for_status()
    return r2.json()


def main():
    parser = argparse.ArgumentParser(description="Post carousel to Instagram")
    parser.add_argument("caption", help="Caption text for the carousel")
    parser.add_argument("image_urls", nargs="+", help="2–10 public HTTPS image URLs")
    parser.add_argument("--user-id", help="Instagram Business User ID (or set INSTAGRAM_USER_ID)")
    parser.add_argument("--token", help="Access token (or set INSTAGRAM_TOKEN)")
    args = parser.parse_args()

    result = post_carousel(args.image_urls, args.caption, args.user_id, args.token)
    print(json.dumps(result, indent=2))
    print(f"\n✓ Carousel published! Post ID: {result.get('id')}", file=sys.stderr)


if __name__ == "__main__":
    main()
