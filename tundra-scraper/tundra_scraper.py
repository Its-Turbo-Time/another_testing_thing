#!/usr/bin/env python3
"""
Tundra Problem Finder
=====================
Searches Reddit and Toyota truck forums for common problems, fixes and
preventive-maintenance tips on 2005-2006 Toyota Tundra (Double Cab 4WD).

HOW IT WORKS (plain language)
-----------------------------
1. For every "issue keyword" (frame rust, ball joint, ...) it searches each source.
2. For every thread it finds, it opens the thread and grabs the best 3-5 replies
   (most upvoted / most liked, or the longest if there are no votes).
3. It pulls out the sentences in those replies that sound like a fix or
   prevention tip ("replaced...", "spray it with...", "torque to...").
4. It writes everything to:
      results/tundra_results.csv   (open in Excel / Google Sheets)
      results/tundra_results.md    (readable table, e.g. on GitHub)
      results/source_status.md     (which sites worked, which blocked us, and why)

It is polite: it checks each site's robots.txt, waits 2+ seconds between
requests, and stops on a site if the site says "slow down" or "go away".

REDDIT: two ways to connect
---------------------------
* With no setup, it uses Reddit's public ".json" pages.
* If you set REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET (see README.md), it uses
  the official API through PRAW instead, which Reddit blocks far less often.

RUN IT
------
    pip install requests beautifulsoup4 praw
    python tundra_scraper.py                 # normal run
    python tundra_scraper.py --max-pages 1   # quicker, first page of results only
"""

import argparse
import csv
import datetime as dt
import os
import re
import sys
import time
import urllib.robotparser
from urllib.parse import quote_plus, urljoin, urlparse

import requests
from bs4 import BeautifulSoup

# ---------------------------------------------------------------------------
# SETTINGS: change these to change what gets searched
# ---------------------------------------------------------------------------

KEYWORDS = [
    "frame rust",
    "ball joint",
    "exhaust manifold",
    "secondary air pump",
    "4WD front differential",
    "warped rotor",
]

SUBREDDITS = ["ToyotaTundra", "ToyotaTrucks", "MechanicAdvice"]

# All four of these forums run XenForo forum software, so one handler
# covers them all.
FORUMS = {
    "TundraSolutions": "https://www.tundrasolutions.com",
    "Tundras.com": "https://www.tundras.com",
    "ToyotaNation": "https://www.toyotanation.com",
    "TundraTalk": "https://www.tundratalk.net",
}

USER_AGENT = "python:tundra-problem-finder:v1.0 (personal maintenance research)"
DELAY_SECONDS = 2.0      # pause between requests to the same site
TOP_REPLIES = 5          # how many replies to read per thread
MAX_THREADS_PER_SEARCH = 15

# A thread counts as "about my truck" if it mentions one of these.
# 2005-2006 Tundras are "first generation" (2000-2006), so those terms count too.
YEAR_PATTERN = re.compile(
    r"\b(2005|2006|'0[56]|\b0[56]\b|first[- ]gen|1st[- ]gen|gen ?1|2000-2006|2004-2006)\b",
    re.I,
)

# Words that suggest a sentence is describing a fix or prevention tip.
FIX_WORDS = re.compile(
    r"\b(replac\w*|fix\w*|repair\w*|install\w*|swap\w*|torque\w*|grease\w*|"
    r"spray\w*|fluid ?film|woolwax|undercoat\w*|rust ?proof\w*|wire ?brush\w*|"
    r"recall\w*|warranty|tsb|bypass\w*|delete|clean\w*|flush\w*|change\w*|"
    r"inspect\w*|check\w*|resurfac\w*|turn(ed)? the rotors|upgrade\w*|"
    r"oem|aftermarket|part ?number|stud\w*|bolt\w*|weld\w*|prevent\w*|"
    r"every \d|miles|should|recommend\w*|i'?d|make sure)\b",
    re.I,
)

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")

# ---------------------------------------------------------------------------
# A polite web client: robots.txt + delays + clear error reporting
# ---------------------------------------------------------------------------


class SiteBlocked(Exception):
    """Raised when a site refuses us, so we stop hitting it and report why."""


class PoliteClient:
    def __init__(self, delay=DELAY_SECONDS):
        self.session = requests.Session()
        self.session.headers["User-Agent"] = USER_AGENT
        self.delay = delay
        self.last_hit = {}       # host -> time of last request
        self.robots = {}         # host -> RobotFileParser (or None if unreadable)

    def _wait_turn(self, host):
        wait = self.delay - (time.time() - self.last_hit.get(host, 0))
        if wait > 0:
            time.sleep(wait)
        self.last_hit[host] = time.time()

    def allowed(self, url):
        """Check the site's robots.txt rules for this URL."""
        p = urlparse(url)
        host = p.netloc
        if host not in self.robots:
            rp = urllib.robotparser.RobotFileParser()
            try:
                self._wait_turn(host)
                r = self.session.get(f"{p.scheme}://{host}/robots.txt", timeout=20)
                if r.status_code == 200:
                    rp.parse(r.text.splitlines())
                    # Honour a Crawl-delay if the site asks for one.
                    cd = rp.crawl_delay(USER_AGENT) or rp.crawl_delay("*")
                    if cd and cd > self.delay:
                        self.delay = min(float(cd), 15.0)
                else:
                    rp.parse([])  # no robots.txt = everything allowed
            except requests.RequestException:
                rp = None
            self.robots[host] = rp
        rp = self.robots[host]
        return True if rp is None else rp.can_fetch(USER_AGENT, url)

    def get(self, url, **kw):
        if not self.allowed(url):
            raise SiteBlocked(f"robots.txt disallows {urlparse(url).path}")
        host = urlparse(url).netloc
        for attempt in range(3):
            self._wait_turn(host)
            try:
                r = self.session.get(url, timeout=30, **kw)
            except requests.RequestException as e:
                if attempt == 2:
                    raise SiteBlocked(f"could not connect ({type(e).__name__}: {str(e)[-160:]})")
                time.sleep(5 * (attempt + 1))
                continue
            if r.status_code == 429:           # "too many requests": back off
                time.sleep(int(r.headers.get("Retry-After", 30)))
                continue
            if r.status_code in (401, 403):
                raise SiteBlocked(f"HTTP {r.status_code}: site refused access (anti-bot or login required)")
            if r.status_code >= 500:
                time.sleep(5 * (attempt + 1))
                continue
            return r
        raise SiteBlocked(f"gave up after repeated errors (last HTTP {r.status_code})")


# ---------------------------------------------------------------------------
# Turning replies into a short "fix / prevention" summary
# ---------------------------------------------------------------------------


def summarize_fixes(texts, keyword, max_chars=400):
    """Pick the sentences from the replies that sound like fixes or tips."""
    picked = []
    kw_words = [w.lower() for w in keyword.split() if len(w) > 2]
    for text in texts:
        text = re.sub(r"\s+", " ", text or "").strip()
        for sentence in re.split(r"(?<=[.!?])\s+", text):
            s = sentence.strip()
            if not (25 <= len(s) <= 300):
                continue
            score = len(FIX_WORDS.findall(s)) + 2 * sum(w in s.lower() for w in kw_words)
            if score >= 2:
                picked.append((score, s))
    picked.sort(key=lambda x: -x[0])
    out, seen = [], set()
    for _, s in picked:
        if s.lower() in seen:
            continue
        seen.add(s.lower())
        if sum(len(x) for x in out) + len(s) > max_chars:
            break
        out.append(s)
    return " | ".join(out) if out else "(no clear fix mentioned in top replies)"


def make_row(source, title, url, date, keyword, reply_texts):
    return {
        "Source": source,
        "Thread Title": title.strip(),
        "URL": url,
        "Date": date,
        "Issue Keyword": keyword,
        "Summary of Fix/Prevention Mentioned": summarize_fixes(reply_texts, keyword),
    }


# ---------------------------------------------------------------------------
# REDDIT
# ---------------------------------------------------------------------------


def reddit_query(sub, keyword):
    q = f'"{keyword}"'
    if sub != "ToyotaTundra":       # other subs cover every truck, so add "tundra"
        q += " tundra"
    return q


def search_reddit_praw(keyword, max_pages, status, strict):
    """Official API route (used when REDDIT_CLIENT_ID/SECRET are set)."""
    import praw

    reddit = praw.Reddit(
        client_id=os.environ["REDDIT_CLIENT_ID"],
        client_secret=os.environ["REDDIT_CLIENT_SECRET"],
        user_agent=USER_AGENT,
    )
    rows = []
    for sub in SUBREDDITS:
        label = f"Reddit r/{sub}"
        try:
            results = reddit.subreddit(sub).search(
                reddit_query(sub, keyword), sort="relevance", time_filter="all",
                limit=max_pages * 25,   # PRAW pages through results for us
            )
            kept = 0
            for post in results:
                post.comment_sort = "top"
                post.comments.replace_more(limit=0)
                top = sorted(post.comments, key=lambda c: -c.score)[:TOP_REPLIES]
                blob = " ".join([post.title, post.selftext] + [c.body for c in top])
                if strict and not YEAR_PATTERN.search(blob):
                    continue
                rows.append(make_row(
                    label, post.title, "https://www.reddit.com" + post.permalink,
                    dt.datetime.fromtimestamp(post.created_utc, dt.timezone.utc).strftime("%Y-%m-%d"),
                    keyword, [post.selftext] + [c.body for c in top]))
                kept += 1
                if kept >= MAX_THREADS_PER_SEARCH:
                    break
                time.sleep(1)
            status.ok(label, kept)
        except Exception as e:  # noqa: BLE001 - report anything that goes wrong
            status.fail(label, f"{type(e).__name__}: {e}")
    return rows


def search_reddit_json(client, keyword, max_pages, status, strict):
    """No-setup route: Reddit's public .json search pages."""
    rows = []
    for sub in SUBREDDITS:
        label = f"Reddit r/{sub}"
        if status.is_blocked(label):
            continue
        try:
            after, kept = None, 0
            for _page in range(max_pages):           # pagination
                url = (f"https://www.reddit.com/r/{sub}/search.json?q="
                       f"{quote_plus(reddit_query(sub, keyword))}"
                       f"&restrict_sr=1&sort=relevance&t=all&limit=25")
                if after:
                    url += f"&after={after}"
                data = client.get(url).json()["data"]
                for child in data["children"]:
                    p = child["data"]
                    c_url = f"https://www.reddit.com{p['permalink'].rstrip('/')}.json?sort=top&limit=20"
                    comments = []
                    try:
                        listing = client.get(c_url).json()[1]["data"]["children"]
                        comments = [c["data"] for c in listing if c["kind"] == "t1"]
                    except (SiteBlocked, ValueError, KeyError, IndexError):
                        pass
                    top = sorted(comments, key=lambda c: -c.get("score", 0))[:TOP_REPLIES]
                    bodies = [c.get("body", "") for c in top]
                    blob = " ".join([p["title"], p.get("selftext", "")] + bodies)
                    if strict and not YEAR_PATTERN.search(blob):
                        continue
                    rows.append(make_row(
                        label, p["title"], "https://www.reddit.com" + p["permalink"],
                        dt.datetime.fromtimestamp(p["created_utc"], dt.timezone.utc).strftime("%Y-%m-%d"),
                        keyword, [p.get("selftext", "")] + bodies))
                    kept += 1
                    if kept >= MAX_THREADS_PER_SEARCH:
                        break
                after = data.get("after")
                if not after or kept >= MAX_THREADS_PER_SEARCH:
                    break
            status.ok(label, kept)
        except SiteBlocked as e:
            status.block(label, str(e) + " - tip: add Reddit API keys (see README) to use the official API")
        except (ValueError, KeyError) as e:
            status.fail(label, f"unexpected response format ({e})")
    return rows


# ---------------------------------------------------------------------------
# FORUMS (XenForo)
# ---------------------------------------------------------------------------
# These forums forbid robots from using their search page, so instead we do
# what a person would do: open the "1st Gen Tundra (2000-2006)" section,
# page through the list of threads, and open the ones whose titles match.

# How to spot each issue in a thread TITLE (people word things differently).
TITLE_PATTERNS = {
    "frame rust": r"rust|rotted|rotting|crossmember|frame (recall|replace\w*|campaign|rot|crack)",
    "ball joint": r"ball ?joints?|\blbj\b|lower joint",
    "exhaust manifold": r"exhaust manifold|manifold (leak|crack|stud|bolt|gasket)|exhaust (leak|tick)|\bticking",
    "secondary air pump": r"air (injection|pump)|secondary air|\baip\b|p24[0-9]{2}|p0418|p1443",
    "4WD front differential": (r"front diff\w*|differential|\bdiff\b|\badd\b|actuator|cv axle|front axle|"
                               r"(4wd|4x4|4 ?lo|4 ?hi)\b.{0,25}(not|won|issue|problem|light|flash|engag|grind|noise|clunk)"),
    "warped rotor": r"rotors?|warp|brake (shudder|pulsat|vibrat)|pulsat|shudder",
}

FIRST_GEN_SECTION = re.compile(
    r"(1st|first)[ -]?gen|\b1[ -]?gen\b|2000\s*[-–]\s*2006|'?00\s*[-–]\s*'?06|gen\s*1", re.I)


# Buy/sell posts are not repair advice, so skip them.
CLASSIFIED = re.compile(
    r"^\W*(wtb|fs|ft|iso|fs/ft|for sale|sold)\b|for sale|parting out|\bselling\b|\$\s?\d", re.I)
CLASSIFIED_SECTION = re.compile(r"classified|for sale|marketplace|vendor|wanted|parts? for sale|swap", re.I)


def title_matches(keyword, title):
    if CLASSIFIED.search(title):
        return False
    # "front differential": skip threads clearly about the REAR differential only.
    if keyword == "4WD front differential" and re.search(r"\brear\b", title, re.I) \
            and not re.search(r"\bfront\b", title, re.I):
        return False
    return re.search(TITLE_PATTERNS.get(keyword, re.escape(keyword)), title, re.I) is not None


def find_first_gen_sections(client, base, tundra_only_site):
    """Find the first-gen Tundra section(s), plus their sub-sections.
    On general Toyota forums (ToyotaNation) the section name must also say "Tundra",
    otherwise we'd pick up first-gen 4Runners, Supras, etc."""
    soup = BeautifulSoup(client.get(f"{base}/forums/").text, "html.parser")
    sections = []
    find_first_gen_sections.seen = []      # remembered for the status report
    for a in soup.select("a[href*='/forums/']"):
        text = a.get_text(" ", strip=True)
        if text and text not in find_first_gen_sections.seen:
            find_first_gen_sections.seen.append(text)
        href = urljoin(base, a.get("href", "")).split("?")[0].split("#")[0]
        if (FIRST_GEN_SECTION.search(text) and (tundra_only_site or re.search(r"tundra", text, re.I))
                and not CLASSIFIED_SECTION.search(text)
                and href.rstrip("/") != f"{base}/forums" and href not in sections):
            sections.append(href)
    # One level down: sub-forums such as "Brakes & Suspension" inside 1st Gen.
    for sec in list(sections):
        try:
            sub = BeautifulSoup(client.get(sec).text, "html.parser")
        except SiteBlocked:
            continue
        for a in sub.select(".node-title a[href*='/forums/'], .subNodeLink[href*='/forums/']"):
            href = urljoin(base, a.get("href", "")).split("?")[0].split("#")[0]
            if href not in sections and not CLASSIFIED_SECTION.search(a.get_text(" ", strip=True)):
                sections.append(href)
    return sections


def list_section_threads(client, section_url, max_pages):
    """Page through a section's thread list. Returns [(title, url, date)]."""
    threads = []
    for page in range(1, max_pages + 1):      # pagination
        url = section_url if page == 1 else section_url.rstrip("/") + f"/page-{page}"
        try:
            r = client.get(url)
        except SiteBlocked:
            break
        if r.status_code != 200:
            break
        soup = BeautifulSoup(r.text, "html.parser")
        items = soup.select(".structItem--thread") or soup.select("[class*='structItem']")
        found = 0
        for item in items:
            a = item.select_one(".structItem-title a[href*='/threads/']") or item.select_one("a[href*='/threads/']")
            if not a:
                continue
            href = re.sub(r"(/threads/[^/]+/).*", r"\1", urljoin(section_url, a["href"]))
            t = item.select_one("time")
            date = t.get("datetime", "")[:10] if t else ""
            threads.append((a.get_text(" ", strip=True), href, date))
            found += 1
        if found == 0 or not soup.select_one("a.pageNav-jump--next, link[rel=next]"):
            break
    return threads


def forum_thread_links_from_rss(client, base, keyword):
    """Last resort: the site-wide RSS feed (only covers recent threads)."""
    r = client.get(f"{base}/forums/-/index.rss")
    if r.status_code != 200:
        return []
    soup = BeautifulSoup(r.text, "html.parser")
    out = []
    for item in soup.find_all("item"):
        title = item.title.get_text() if item.title else ""
        guid = item.guid.get_text(strip=True) if item.guid else ""
        if guid and title_matches(keyword, title) and re.search(r"tundra", title, re.I):
            out.append((title, guid, ""))
    return out


def read_forum_thread(client, url):
    """Open a thread and return (title, date, [best reply texts], full_text)."""
    soup = BeautifulSoup(client.get(url).text, "html.parser")
    h1 = soup.select_one("h1.p-title-value") or soup.find("h1")
    title = h1.get_text(" ", strip=True) if h1 else url
    posts = []
    for art in soup.select("article.message, [data-content^='post-']"):
        body = art.select_one(".bbWrapper, .message-body")
        if not body:
            continue
        for quote in body.select("blockquote, .bbCodeBlock--quote"):
            quote.decompose()              # drop quoted text so we don't double count
        text = body.get_text(" ", strip=True)
        t = art.select_one("time")
        date = (t.get("datetime", "")[:10] if t else "")
        likes = 0
        bar = art.select_one(".reactionsBar, .likesBar")
        if bar:
            nums = re.findall(r"(\d+)\s+others?", bar.get_text(" "))
            names = bar.select("a.reactionsBar-link bdi, a.username")
            likes = len(names) + (int(nums[0]) if nums else 0)
        posts.append({"text": text, "date": date, "likes": likes})
    if not posts:
        return title, "", [], ""
    first, replies = posts[0], posts[1:]
    # Best replies: most likes first; if nobody liked anything, the most detailed.
    replies.sort(key=lambda p: (p["likes"], len(p["text"])), reverse=True)
    top = [first["text"]] + [p["text"] for p in replies[:TOP_REPLIES]]
    full = " ".join(p["text"] for p in posts)
    return title, first["date"], top, full


def crawl_forum(client, name, base, max_pages, status, strict):
    """Search one forum for every keyword. Returns result rows."""
    rows = []
    try:
        candidates = {}   # keyword -> [(title, url, date)]
        sections = find_first_gen_sections(client, base, "tundra" in base.lower())
        if sections:
            status.note(name, f"browsing {len(sections)} first-gen section(s): " + ", ".join(sections[:5]))
            listed = []
            for sec in sections:
                listed += list_section_threads(client, sec, max_pages)
            for kw in KEYWORDS:
                candidates[kw] = [t for t in listed if title_matches(kw, t[0])]
            method, in_first_gen = "browse 1st-gen section", True
        else:
            seen = ", ".join(getattr(find_first_gen_sections, "seen", [])[:40]) or "none"
            status.note(name, "no first-gen Tundra section found; used RSS feed (recent threads only). "
                              f"Sections seen: {seen}")
            for kw in KEYWORDS:
                candidates[kw] = forum_thread_links_from_rss(client, base, kw)
            method, in_first_gen = "RSS", False

        opened = {}   # url -> thread data, so a thread matching 2 keywords is read once
        for kw in KEYWORDS:
            kept = 0
            for title, link, date in candidates[kw]:
                if kept >= MAX_THREADS_PER_SEARCH:
                    break
                if link not in opened:
                    try:
                        opened[link] = read_forum_thread(client, link)
                    except SiteBlocked as e:
                        status.note(name, f"could not open a thread: {e}")
                        opened[link] = None
                data = opened[link]
                if not data:
                    continue
                t_title, t_date, top, full = data
                # Threads in the 1st-gen section are already about 2000-2006 trucks.
                if strict and not in_first_gen and not YEAR_PATTERN.search(t_title + " " + full):
                    continue
                rows.append(make_row(name, t_title or title, link, t_date or date, kw, top))
                kept += 1
            print(f"  {name} / {kw}: {kept} threads", flush=True)
            status.ok(name, kept, method)
    except SiteBlocked as e:
        status.block(name, str(e))
    return rows


# ---------------------------------------------------------------------------
# Keeping track of what worked, so nothing fails silently
# ---------------------------------------------------------------------------


class Status:
    def __init__(self):
        self.data = {}   # label -> dict

    def _get(self, label):
        return self.data.setdefault(label, {"rows": 0, "state": "OK", "notes": [], "methods": set()})

    def ok(self, label, n, method=None):
        d = self._get(label)
        d["rows"] += n
        if method:
            d["methods"].add(method)

    def block(self, label, why):
        d = self._get(label)
        d["state"] = "BLOCKED"
        d["notes"].append(why)
        print(f"  !! {label} BLOCKED: {why}", flush=True)

    def fail(self, label, why):
        d = self._get(label)
        if d["state"] == "OK":
            d["state"] = "ERROR"
        d["notes"].append(why)
        print(f"  !! {label} error: {why}", flush=True)

    def note(self, label, msg):
        d = self._get(label)
        if msg not in d["notes"]:
            d["notes"].append(msg)
            print(f"  -- {label}: {msg}", flush=True)

    def is_blocked(self, label):
        return self.data.get(label, {}).get("state") == "BLOCKED"

    def markdown(self):
        lines = ["| Source | Status | Threads found | Method | Notes |", "|---|---|---|---|---|"]
        for label, d in self.data.items():
            notes = "; ".join(d["notes"][:4]).replace("|", "/") or "-"
            lines.append(f"| {label} | {d['state']} | {d['rows']} | "
                         f"{', '.join(sorted(d['methods'])) or '-'} | {notes} |")
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# Saving results
# ---------------------------------------------------------------------------

COLUMNS = ["Source", "Thread Title", "URL", "Date", "Issue Keyword",
           "Summary of Fix/Prevention Mentioned"]


def save(rows, status, mode):
    os.makedirs(OUT_DIR, exist_ok=True)
    # Same thread found under two keywords? Keep one row per thread+keyword.
    seen, unique = set(), []
    for r in rows:
        key = (r["URL"], r["Issue Keyword"])
        if key not in seen:
            seen.add(key)
            unique.append(r)
    unique.sort(key=lambda r: (r["Issue Keyword"], r["Source"], r["Date"]))

    with open(os.path.join(OUT_DIR, "tundra_results.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(unique)

    def cell(s):
        return str(s).replace("|", "/").replace("\n", " ")

    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    md = [f"# 2005-2006 Toyota Tundra: problems & fixes", "",
          f"_Generated {now} - {len(unique)} threads - Reddit mode: {mode}_", ""]
    for kw in KEYWORDS:
        group = [r for r in unique if r["Issue Keyword"] == kw]
        md += [f"## {kw} ({len(group)})", ""]
        if not group:
            md += ["_No matching threads found._", ""]
            continue
        md += ["| " + " | ".join(COLUMNS) + " |", "|" + "---|" * len(COLUMNS)]
        for r in group:
            r2 = dict(r)
            r2["URL"] = f"[link]({r['URL']})"
            md.append("| " + " | ".join(cell(r2[c]) for c in COLUMNS) + " |")
        md.append("")
    with open(os.path.join(OUT_DIR, "tundra_results.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md))

    with open(os.path.join(OUT_DIR, "source_status.md"), "w", encoding="utf-8") as f:
        f.write(f"# Source status ({now})\n\n{status.markdown()}\n")
    return unique


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--max-pages", type=int, default=3, help="result pages per search (default 3)")
    ap.add_argument("--forum-pages", type=int, default=25,
                    help="thread-list pages to read per forum section (default 25)")
    ap.add_argument("--loose", action="store_true",
                    help="keep threads even if they never mention 2005/2006/first-gen")
    ap.add_argument("--skip-reddit", action="store_true")
    ap.add_argument("--skip-forums", action="store_true")
    args = ap.parse_args()
    strict = not args.loose

    client = PoliteClient()
    status = Status()
    rows = []
    use_praw = bool(os.environ.get("REDDIT_CLIENT_ID") and os.environ.get("REDDIT_CLIENT_SECRET"))
    mode = "official API (PRAW)" if use_praw else "public .json pages"

    if not args.skip_reddit:
        for kw in KEYWORDS:
            print(f"\n=== Reddit ({mode}): {kw} ===", flush=True)
            if use_praw:
                rows += search_reddit_praw(kw, args.max_pages, status, strict)
            else:
                rows += search_reddit_json(client, kw, args.max_pages, status, strict)
    if not args.skip_forums:
        for name, base in FORUMS.items():
            print(f"\n=== Forum: {name} ===", flush=True)
            rows += crawl_forum(client, name, base, args.forum_pages, status, strict)

    unique = save(rows, status, mode)
    print("\n" + "=" * 60)
    print(f"Done. {len(unique)} threads saved to {OUT_DIR}/")
    print(status.markdown())
    if not unique:
        print("\nNo results at all - see the Notes column above for why.")
        sys.exit(1)


if __name__ == "__main__":
    main()
