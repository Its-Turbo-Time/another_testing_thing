# Tundra Problem Finder

Finds common problems, fixes and maintenance tips for **2005–2006 Toyota Tundra (Double Cab 4WD)**
on Reddit and four Toyota truck forums, then saves one table of results.

## Where the results are

After each run, look in [`results/`](results/):

| File | What it is |
|---|---|
| `tundra_results.md` | Readable table grouped by issue. Opens nicely on GitHub, including on a phone |
| `tundra_results.csv` | The same data, for Excel or Google Sheets |
| `source_status.md` | Which sites worked, which blocked the script, and why |

Columns: **Source | Thread Title | URL | Date | Issue Keyword | Summary of Fix/Prevention Mentioned**

## How it runs on its own (no computer needed)

A GitHub Action (`.github/workflows/tundra-scraper.yml`) runs the script on GitHub's servers:

- **every time the script changes**
- **every Monday** automatically, once this is merged into `main`
- **on demand**: open the repo on GitHub → **Actions** tab → **Tundra scraper** → **Run workflow**
  (on mobile, use "Desktop site" in your browser if the button doesn't show; this also needs the change merged into `main`)

Each run commits fresh results into `results/`. A short status table is also shown on the run's summary page.

## How it works, step by step

1. **Search**: for each keyword (frame rust, ball joint, exhaust manifold, secondary air pump,
   4WD front differential, warped rotor) it searches each subreddit and forum, going through
   up to 3 pages of results.
2. **Keep only relevant threads**: a thread stays only if it mentions 2005, 2006, '05/'06 or "first gen".
   (2005–2006 are the last years of the first-generation Tundra.)
3. **Read the best replies**: it takes the top 5 replies by upvotes or likes, or the longest replies if no one voted.
4. **Summarize fixes**: it picks out sentences that sound like a fix or tip (replaced, sprayed,
   torque, recall, Fluid Film...). This is simple keyword matching, not AI, so open the link for the full picture.
5. **Be polite**: it checks each site's `robots.txt`, waits at least 2 seconds between requests,
   and backs off when a site says "too many requests".
6. **Never fail silently**: if a site blocks it, `source_status.md` says which site and why.

### How each forum is searched

All four forums run the same forum software (XenForo). The script first tries the forum's own
search page. If `robots.txt` forbids that, or the site requires a login, it falls back to the
site's public **RSS feed**. RSS only covers recent threads, so you'll see fewer results from that site.

## Optional: Reddit API keys (more reliable Reddit results)

Without keys, the script uses Reddit's public `.json` pages. Reddit often blocks these from
cloud servers like GitHub's. If `source_status.md` shows Reddit as **BLOCKED**, add keys:

1. Log into Reddit and go to **https://www.reddit.com/prefs/apps** (choose "Desktop site" on a phone).
2. Scroll to the bottom and tap **"create another app…"** (or "are you a developer? create an app").
3. Fill in:
   - **name**: `tundra-finder`
   - choose **script**
   - **redirect uri**: `http://localhost:8080` (required but unused)
4. Tap **create app**. You'll see:
   - **client ID**: the short code under the app name (below "personal use script")
   - **secret**: the longer code next to "secret"
   - Reddit now reviews some new API apps. If you get a form about Reddit's API terms or
     "Responsible Builder Policy", fill it in as personal, non-commercial research and wait for approval.
5. On GitHub, open this repo → **Settings** → **Secrets and variables** → **Actions** → **New repository secret**.
   Add two secrets:
   - `REDDIT_CLIENT_ID` = the client ID
   - `REDDIT_CLIENT_SECRET` = the secret
6. Run the workflow again. The script will automatically switch to the official API.

**Never paste these keys into a chat, an issue or a file in the repo.** Only put them in GitHub Secrets.

## Running it on your own computer (optional)

```bash
pip install requests beautifulsoup4 praw
cd tundra-scraper
python tundra_scraper.py                # full run (about 20–60 minutes because of the polite delays)
python tundra_scraper.py --max-pages 1  # quicker
python tundra_scraper.py --loose        # don't require a 2005/2006 mention
```

## Changing what it searches

Open `tundra_scraper.py` and edit the lists near the top: `KEYWORDS`, `SUBREDDITS`, `FORUMS`.
