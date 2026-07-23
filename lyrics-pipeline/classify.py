"""
Classify unprocessed lyric_chunks for two boolean themes using the Claude API:

  - cremation_theme:  any theme around cremation or burning of bodies as a
                       burial method (not general "burning" imagery like
                       burning love/desire).
  - aggression_theme: the chunk's theme includes aggression (threats,
                       violence, fighting, hostility directed at someone).

Requires ANTHROPIC_API_KEY in the environment, unless --dry-run is passed,
in which case a deterministic keyword stub is used instead (useful for
testing the pipeline plumbing without API access or cost).

Resumable: only chunks with classified_at IS NULL are picked up, so this
can be safely re-run after an interruption.
"""
import argparse
import os
import re
import time

from db import connect

TOOL_NAME = "classify_lyrics_chunk"
TOOL_SCHEMA = {
    "name": TOOL_NAME,
    "description": "Record whether the given lyrics excerpt contains each theme.",
    "input_schema": {
        "type": "object",
        "properties": {
            "cremation_theme": {
                "type": "boolean",
                "description": (
                    "True if the excerpt describes, alludes to, or is about "
                    "cremation, or burning of a body as a method of burial/"
                    "disposing of the dead. False for unrelated fire imagery "
                    "(e.g. burning love, burning desire, a house fire)."
                ),
            },
            "aggression_theme": {
                "type": "boolean",
                "description": (
                    "True if the excerpt's theme includes aggression: "
                    "threats, violence, fighting, anger, or hostility "
                    "directed at someone or something. False for mere "
                    "intensity or passion without hostility."
                ),
            },
        },
        "required": ["cremation_theme", "aggression_theme"],
    },
}

SYSTEM_PROMPT = (
    "You are labeling song lyric excerpts for a research dataset. "
    "For the given excerpt, call the classify_lyrics_chunk tool with your "
    "judgment for each field. Judge the excerpt on its own; if a theme is "
    "absent, mark it false rather than guessing."
)


def classify_dry_run(text: str) -> tuple[bool, bool]:
    """Keyword stub for testing without API access. Not for real research use."""
    t = text.lower()
    cremation = bool(re.search(r"\b(cremat\w*|ashes to ashes|burn(ed|t)? (the |her |his |their )?body|funeral pyre)\b", t))
    aggression = bool(re.search(r"\b(kill|fight|punch|attack|threat\w*|rage|violent|stab|shoot|choke)\b", t))
    return cremation, aggression


def classify_live(client, model: str, text: str) -> tuple[bool, bool]:
    resp = client.messages.create(
        model=model,
        max_tokens=200,
        system=SYSTEM_PROMPT,
        tools=[TOOL_SCHEMA],
        tool_choice={"type": "tool", "name": TOOL_NAME},
        messages=[{"role": "user", "content": text}],
    )
    for block in resp.content:
        if block.type == "tool_use" and block.name == TOOL_NAME:
            return bool(block.input["cremation_theme"]), bool(block.input["aggression_theme"])
    raise RuntimeError(f"Model did not return a tool_use block: {resp.content!r}")


def parse_args():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db", default="lyrics.db")
    p.add_argument("--model", default="claude-haiku-4-5-20251001",
                    help="Cheap/fast model recommended given likely chunk volume")
    p.add_argument("--batch-commit", type=int, default=50,
                    help="Commit to sqlite every N classified chunks")
    p.add_argument("--limit", type=int, default=None,
                    help="Stop after N chunks (useful for testing/cost control)")
    p.add_argument("--dry-run", action="store_true",
                    help="Use keyword stub instead of calling the Claude API")
    p.add_argument("--max-retries", type=int, default=5)
    return p.parse_args()


def main():
    args = parse_args()
    conn = connect(args.db)

    client = None
    if not args.dry_run:
        if not os.environ.get("ANTHROPIC_API_KEY"):
            raise SystemExit("ANTHROPIC_API_KEY is not set. Set it, or pass --dry-run to test "
                              "with the keyword stub instead.")
        import anthropic
        client = anthropic.Anthropic()

    rows = conn.execute(
        "SELECT id, chunk_text FROM lyric_chunks WHERE classified_at IS NULL"
        + (f" LIMIT {int(args.limit)}" if args.limit else "")
    ).fetchall()

    print(f"Classifying {len(rows):,} chunks ({'dry-run stub' if args.dry_run else args.model})...")

    done = 0
    for chunk_id, text in rows:
        if args.dry_run:
            cremation, aggression = classify_dry_run(text)
        else:
            for attempt in range(args.max_retries):
                try:
                    cremation, aggression = classify_live(client, args.model, text)
                    break
                except Exception as e:
                    if attempt == args.max_retries - 1:
                        raise
                    wait = 2 ** attempt
                    print(f"  chunk {chunk_id} failed ({e}); retrying in {wait}s", flush=True)
                    time.sleep(wait)

        conn.execute(
            """UPDATE lyric_chunks
               SET cremation_theme = ?, aggression_theme = ?, classified_at = datetime('now')
               WHERE id = ?""",
            (cremation, aggression, chunk_id),
        )
        done += 1
        if done % args.batch_commit == 0:
            conn.commit()
            print(f"  classified {done:,}/{len(rows):,}", flush=True)

    conn.commit()
    print(f"Done. Classified {done:,} chunks.")


if __name__ == "__main__":
    main()
