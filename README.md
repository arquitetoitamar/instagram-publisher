# instagram-publisher — Claude Code Skill

Publish images, carousels, and scheduled posts to Instagram Business accounts directly from Claude Code, using the Meta Graph API.

---

## What this skill does

With this skill installed, you can talk to Claude Code naturally:

> "Post this product photo to Instagram with the caption 'New drop! #fashion'"

> "Schedule a carousel of 4 images for Friday at 18h"

> "I want to automate my Instagram posts — help me set it up"

Claude will handle the Meta API calls, validate inputs, and return the post ID when done.

---

## Requirements

- Python 3.10+ with `requests` installed (`pip install requests`)
- An **Instagram Business** or **Creator** account (not personal)
- A **Facebook Page** linked to that Instagram account
- A **Meta Developer App** with the right permissions (details below)

---

## Step 1 — Create a Meta Developer App

1. Go to [developers.facebook.com](https://developers.facebook.com) and sign in with the Facebook account that manages your Instagram Business.
2. Click **My Apps** → **Create App**.
3. Choose app type: **Business**.
4. Fill in a name (e.g. `my-instagram-bot`) and contact email.
5. On the dashboard, click **Add Product** and select **Instagram Graph API**.

---

## Step 2 — Add Permissions

In the left sidebar: **App Review** → **Permissions and Features**.

Request (or add for testing):
| Permission | Purpose |
|---|---|
| `instagram_basic` | Read account info |
| `instagram_content_publish` | Create and publish posts |
| `pages_read_engagement` | Read the linked Facebook Page |

> **For development only**: go to **Roles** → **Test Users** → add your own account. This lets you test without going through App Review.

---

## Step 3 — Generate a Token

1. Open [Graph API Explorer](https://developers.facebook.com/tools/explorer/).
2. In the top right, select your app.
3. Under **User or Page**, select your **Facebook Page** (not your personal profile).
4. Click **Add a Permission** and add all three permissions above.
5. Click **Generate Access Token** and authorize.

This gives you a **short-lived token** (valid ~1 hour).

---

## Step 4 — Exchange for a Long-lived Token (~60 days)

Replace the placeholders and run:

```bash
curl "https://graph.facebook.com/oauth/access_token\
?grant_type=fb_exchange_token\
&client_id=YOUR_APP_ID\
&client_secret=YOUR_APP_SECRET\
&fb_exchange_token=YOUR_SHORT_LIVED_TOKEN"
```

You'll get back:
```json
{
  "access_token": "EAABs...(long string)...",
  "token_type": "bearer",
  "expires_in": 5183944
}
```

Save the `access_token` value — this is your `INSTAGRAM_TOKEN`.

> Your App ID and App Secret are in: **App Dashboard** → **Settings** → **Basic**.

---

## Step 5 — Get Your Instagram User ID

First, get your Facebook Page ID:

```bash
curl "https://graph.facebook.com/v19.0/me/accounts?access_token=YOUR_TOKEN"
```

Response includes a list of pages. Grab the `id` of your page, then:

```bash
curl "https://graph.facebook.com/v19.0/PAGE_ID\
?fields=instagram_business_account\
&access_token=YOUR_TOKEN"
```

Response:
```json
{
  "instagram_business_account": {
    "id": "17841400000000000"
  },
  "id": "PAGE_ID"
}
```

Save the inner `id` — this is your `INSTAGRAM_USER_ID`.

---

## Step 6 — Set Environment Variables

Add to your shell profile (`.zshrc`, `.bashrc`, or `.env`):

```bash
export INSTAGRAM_USER_ID="17841400000000000"
export INSTAGRAM_TOKEN="EAABs..."
```

Reload: `source ~/.zshrc`

---

## Step 7 — Install the Skill in Claude Code

### Option A — From `.skill` file (recommended)

```bash
# If you have the packaged .skill file:
claude skill install instagram-publisher.skill
```

### Option B — From this directory

Copy this folder into your Claude Code skills directory:

```bash
cp -r instagram-publisher ~/.claude/skills/
```

Then reload Claude Code.

### Option C — From GitHub (after publishing)

```bash
claude skill install https://github.com/YOUR_USERNAME/instagram-publisher
```

---

## Usage Examples

Once installed, just talk to Claude:

```
Post this image to Instagram: https://mysite.com/photo.jpg
Caption: Behind the scenes of our latest shoot 📸 #behindthescenes #photography
```

```
Publish a carousel with these 3 images:
- https://mysite.com/img1.jpg
- https://mysite.com/img2.jpg
- https://mysite.com/img3.jpg
Caption: Our new collection is here! Swipe to see all pieces 👉 #newcollection
```

```
Schedule a post for next Monday at 9am:
Image: https://mysite.com/monday-post.jpg
Caption: Start your week right! ☀️ #motivation
```

---

## Standalone Scripts

The `scripts/` folder contains standalone Python scripts you can use independently:

```bash
# Single image
python scripts/post_image.py "https://example.com/photo.jpg" "My caption #tag"

# Carousel
python scripts/post_carousel.py "Carousel caption" "https://img1.jpg" "https://img2.jpg" "https://img3.jpg"

# Scheduled post
python scripts/schedule_post.py "https://example.com/photo.jpg" "Caption" "2025-12-31T18:00:00"
```

All scripts respect `INSTAGRAM_USER_ID` and `INSTAGRAM_TOKEN` from the environment, or accept `--user-id` / `--token` flags.

---

## Common Errors

| Error | Cause | Fix |
|---|---|---|
| Code `190` | Token expired | Refresh your long-lived token |
| Code `10` | Missing permission | Ensure `instagram_content_publish` is added |
| Code `100` | Invalid image URL | Image must be public HTTPS |
| Code `24` | Not a Business account | Convert Instagram account in app settings |
| Code `9007` | Scheduling time invalid | Must be 10min–75 days from now |

---

## Image Requirements

- Format: JPEG
- Minimum: 320 × 320 px
- Maximum: 1440 px on longest side
- Aspect ratio: between 4:5 and 1.91:1
- URL: must be public (no auth, no redirect)

---

## Token Refresh

Long-lived tokens last ~60 days and can be renewed before expiry:

```bash
curl "https://graph.facebook.com/oauth/access_token\
?grant_type=fb_exchange_token\
&client_id=YOUR_APP_ID\
&client_secret=YOUR_APP_SECRET\
&fb_exchange_token=YOUR_CURRENT_TOKEN"
```

---

## License

MIT
# instagram-publisher
