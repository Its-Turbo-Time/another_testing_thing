# Lyrics theme-flagging pipeline

Ingests a Genius-scrape lyrics CSV into SQLite, filters to pre-2021 songs,
splits each song's lyrics into chunks, and uses Claude to fill in two
boolean fields per chunk (rolled up to the song level):

- `cremation_theme` — cremation/burning of a body as a burial method
- `aggression_theme` — the lyrics' theme includes aggression

## 1. Get the dataset

Best free/most-complete option for research: the Genius lyrics scrape
circulated as the **"5 Million Song Lyrics Dataset"**
(https://www.kaggle.com/datasets/nikhilnayak123/5-million-song-lyrics-dataset,
mirrored on Hugging Face as e.g. `Dr3dre/Genius-song-lyrics-cleaned`).
~5M songs, multilingual, includes a `year` column. Research/non-commercial
use only — Genius doesn't hold the underlying lyric copyrights.

Download it wherever you have Kaggle/Hugging Face access (this sandbox's
network policy blocks both, so it wasn't downloaded here):

```bash
# Kaggle CLI (needs ~/.kaggle/kaggle.json credentials)
pip install kaggle
kaggle datasets download -d nikhilnayak123/5-million-song-lyrics-dataset -p data --unzip

# or via Hugging Face
pip install huggingface_hub
huggingface-cli download Dr3dre/Genius-song-lyrics-cleaned --repo-type dataset --local-dir data
```

If the column names differ from `title,tag,artist,year,views,lyrics,id,language`,
pass `--col-*` overrides to `ingest.py` (see `--help`).

## 2. Install deps

```bash
pip install -r requirements.txt
```

## 3. Run the pipeline

```bash
python ingest.py data/song_lyrics.csv --db lyrics.db --max-year 2020
python chunker.py --db lyrics.db --max-chars 1000
export ANTHROPIC_API_KEY=sk-ant-...
python classify.py --db lyrics.db --model claude-haiku-4-5-20251001
python aggregate.py --db lyrics.db
```

Each step is idempotent/resumable:
- `ingest.py` uses `INSERT OR IGNORE` keyed on the source id.
- `chunker.py` skips songs that already have chunks.
- `classify.py` only processes chunks where `classified_at IS NULL`, and
  commits every `--batch-commit` rows, so a Ctrl-C or crash mid-run loses
  at most one partial batch.
- `aggregate.py` re-derives song-level flags from whatever chunks have
  been classified so far.

Use `--limit N` on `classify.py` to test on a small slice before running
the full corpus, and `--model claude-sonnet-5` instead of the default
Haiku if you want higher accuracy on ambiguous/subtextual chunks at higher
cost — Haiku is the recommended default given likely chunk volume in the
millions.

### Testing without API access or a dataset

`sample_data/sample_lyrics.csv` is a small synthetic fixture (7 rows,
including one post-2021 row to verify the year filter, one Spanish row,
and rows designed to hit/miss each theme). `classify.py --dry-run` uses a
keyword stub instead of calling Claude, so you can validate the whole
ingest → chunk → classify → aggregate flow with no network or API key:

```bash
python ingest.py sample_data/sample_lyrics.csv --db test.db --max-year 2020
python chunker.py --db test.db
python classify.py --db test.db --dry-run
python aggregate.py --db test.db
```

The dry-run stub is keyword matching only — good for exercising the
pipeline's plumbing, not a substitute for the real classifier's judgment.

## Schema

See `schema.sql`. `songs` holds one row per track with aggregated
`cremation_theme` / `aggression_theme` booleans and a `flags_complete`
flag; `lyric_chunks` holds the per-chunk text and per-chunk booleans that
feed the aggregation.
