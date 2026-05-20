---
name: instagram-publisher
description: >
  Publish posts to Instagram Business accounts via Meta's Graph API.
  Use this skill whenever the user wants to: post a photo or image to Instagram,
  publish a carousel (multiple images) on Instagram, schedule an Instagram post
  for a future time, upload content to Instagram via API, automate Instagram
  publishing, use the Meta Graph API for Instagram content, or manage Instagram
  Business content programmatically. Also trigger when the user mentions
  "postar no Instagram", "publicar no Instagram", "agendar post Instagram",
  "carrossel Instagram", "Meta API Instagram", or any variation of publishing
  to Instagram programmatically. Do NOT wait for the user to say "use the skill"
  — if the intent is clearly Instagram publishing, jump in immediately.
---

# Instagram Publisher

Publish images, carousels, and scheduled posts to Instagram Business accounts using the Meta Graph API.

## Prerequisites

Before posting, the user must have:
- An Instagram **Business** or **Creator** account (not personal)
- A **Facebook Page** linked to that Instagram account
- A **Meta App** with `instagram_content_publish` permission
- A valid **long-lived access token** (see Setup section if missing)

Check for credentials in environment variables first:
```
INSTAGRAM_USER_ID   - Instagram Business User ID (numeric)
INSTAGRAM_TOKEN     - Long-lived Page Access Token
```

If missing, ask the user to provide them or walk through setup.

---

## Setup: Getting Credentials

If the user doesn't have credentials yet, walk them through these steps (or point to README.md for the full visual guide):

### Step 1 — Create a Meta App
1. Go to [developers.facebook.com](https://developers.facebook.com) → **My Apps** → **Create App**
2. Choose **Business** type
3. Add product: **Instagram Graph API**

### Step 2 — Configure Permissions
In App Dashboard → **App Review** → **Permissions and Features**, request:
- `instagram_basic`
- `instagram_content_publish`
- `pages_read_engagement`

For testing (before review), add your account as a Test User in **Roles**.

### Step 3 — Get a Short-lived Token
Go to [Graph API Explorer](https://developers.facebook.com/tools/explorer/):
1. Select your app
2. Select your Page under **User or Page**
3. Add permissions above
4. Click **Generate Access Token**

### Step 4 — Exchange for Long-lived Token
```bash
curl "https://graph.facebook.com/oauth/access_token\
?grant_type=fb_exchange_token\
&client_id=YOUR_APP_ID\
&client_secret=YOUR_APP_SECRET\
&fb_exchange_token=SHORT_LIVED_TOKEN"
```
Long-lived tokens last ~60 days. Save the result as `INSTAGRAM_TOKEN`.

### Step 5 — Get Instagram User ID
```bash
curl "https://graph.facebook.com/v19.0/me/accounts?access_token=YOUR_TOKEN"
# From the page ID, get the Instagram Business Account:
curl "https://graph.facebook.com/v19.0/PAGE_ID?fields=instagram_business_account&access_token=YOUR_TOKEN"
```
Save the `id` value as `INSTAGRAM_USER_ID`.

---

## Posting a Single Image

Use the script at `scripts/post_image.py`. The two-step Meta API flow:
1. **Create container** — uploads the image URL and caption
2. **Publish container** — makes it live on Instagram

```python
# scripts/post_image.py
import requests
import os
import sys
import json

def post_image(image_url: str, caption: str, user_id: str = None, token: str = None) -> dict:
    user_id = user_id or os.environ["INSTAGRAM_USER_ID"]
    token = token or os.environ["INSTAGRAM_TOKEN"]
    base = "https://graph.facebook.com/v19.0"

    # Step 1: Create media container
    r = requests.post(f"{base}/{user_id}/media", data={
        "image_url": image_url,
        "caption": caption,
        "access_token": token,
    })
    r.raise_for_status()
    container_id = r.json()["id"]

    # Step 2: Publish
    r2 = requests.post(f"{base}/{user_id}/media_publish", data={
        "creation_id": container_id,
        "access_token": token,
    })
    r2.raise_for_status()
    return r2.json()

if __name__ == "__main__":
    # Usage: python post_image.py "https://..." "Caption text #hashtag"
    result = post_image(sys.argv[1], sys.argv[2])
    print(json.dumps(result, indent=2))
```

**Important**: `image_url` must be a publicly accessible HTTPS URL. The image must be a JPEG, minimum 320px, maximum 1440px on the longest side.

---

## Posting a Carousel

Carousels require 2–10 images. Use `scripts/post_carousel.py`:

```python
# scripts/post_carousel.py
import requests
import os
import sys
import json

def post_carousel(image_urls: list[str], caption: str, user_id: str = None, token: str = None) -> dict:
    user_id = user_id or os.environ["INSTAGRAM_USER_ID"]
    token = token or os.environ["INSTAGRAM_TOKEN"]
    base = "https://graph.facebook.com/v19.0"

    # Step 1: Create a container for each image
    item_ids = []
    for url in image_urls:
        r = requests.post(f"{base}/{user_id}/media", data={
            "image_url": url,
            "is_carousel_item": "true",
            "access_token": token,
        })
        r.raise_for_status()
        item_ids.append(r.json()["id"])

    # Step 2: Create carousel container
    r = requests.post(f"{base}/{user_id}/media", data={
        "media_type": "CAROUSEL",
        "children": ",".join(item_ids),
        "caption": caption,
        "access_token": token,
    })
    r.raise_for_status()
    carousel_id = r.json()["id"]

    # Step 3: Publish
    r2 = requests.post(f"{base}/{user_id}/media_publish", data={
        "creation_id": carousel_id,
        "access_token": token,
    })
    r2.raise_for_status()
    return r2.json()

if __name__ == "__main__":
    # Usage: python post_carousel.py "Caption" "url1" "url2" "url3"
    result = post_carousel(sys.argv[2:], sys.argv[1])
    print(json.dumps(result, indent=2))
```

---

## Scheduling a Post

Schedule posts by passing `published=false` and a Unix timestamp for `scheduled_publish_time`. Posts must be scheduled at least 10 minutes ahead and at most 75 days in the future.

```python
# scripts/schedule_post.py
import requests
import os
import sys
import json
from datetime import datetime, timezone

def schedule_post(image_url: str, caption: str, publish_at: datetime,
                  user_id: str = None, token: str = None) -> dict:
    user_id = user_id or os.environ["INSTAGRAM_USER_ID"]
    token = token or os.environ["INSTAGRAM_TOKEN"]
    base = "https://graph.facebook.com/v19.0"

    ts = int(publish_at.astimezone(timezone.utc).timestamp())

    r = requests.post(f"{base}/{user_id}/media", data={
        "image_url": image_url,
        "caption": caption,
        "published": "false",
        "scheduled_publish_time": str(ts),
        "access_token": token,
    })
    r.raise_for_status()
    container_id = r.json()["id"]

    r2 = requests.post(f"{base}/{user_id}/media_publish", data={
        "creation_id": container_id,
        "access_token": token,
    })
    r2.raise_for_status()
    return r2.json()

if __name__ == "__main__":
    # Usage: python schedule_post.py "https://..." "Caption" "2025-12-31T18:00:00"
    publish_at = datetime.fromisoformat(sys.argv[3])
    result = schedule_post(sys.argv[1], sys.argv[2], publish_at)
    print(json.dumps(result, indent=2))
```

---

## Handling Common Errors

| Error Code | Meaning | Fix |
|---|---|---|
| `190` | Token expired or invalid | Refresh the long-lived token |
| `10` | Insufficient permissions | Add `instagram_content_publish` to your app |
| `100` | Invalid parameter | Check image URL is public HTTPS |
| `24` | Account not a Business/Creator | Convert Instagram account type |
| `9007` | Scheduling time out of range | Must be 10min–75days from now |

When an API call fails, always print the full error response body — Meta's error messages are detailed and actionable.

---

## Workflow Summary

When the user asks to publish to Instagram:
1. Check for `INSTAGRAM_USER_ID` and `INSTAGRAM_TOKEN` in environment
2. If missing, walk through the Setup section above
3. Confirm the post type: single image, carousel, or scheduled
4. For image URLs: verify they are public HTTPS links
5. Run the appropriate script (or inline equivalent)
6. Return the post ID on success, or the full error on failure

Always confirm the post details with the user before publishing if there's any ambiguity about the caption, images, or timing.
