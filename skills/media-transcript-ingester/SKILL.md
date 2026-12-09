---
name: media-transcript-ingester
description: >
  Ingest YouTube videos/playlists/channels and podcast RSS feeds into normalized
  transcript evidence packs with light timestamp segments. Use whenever the user
  asks to download captions, extract transcripts, transcribe a podcast episode,
  process a YouTube playlist into text, build a media evidence archive, or fill
  gaps with local ASR — even if they say Whisper. Routing rule: use
  human-authored transcripts (publisher/human captions, Podcasting 2.0
  transcripts, official subtitles) when they exist; run the repo Parakeet CLI
  (not Whisper) on everything else. YouTube auto-generated captions are NOT an
  acceptable transcript tier — their presence is the signal that Parakeet ASR
  is required. Also use for TangoAtlas / research ingestion workflows that need
  provenance, manifests, and segment anchors.
compatibility: Requires yt-dlp and ffmpeg on PATH. Parakeet ASR needs macOS + VibeSonic Parakeet TDT v3 (or PARAKEET_MODEL_DIR) and the Swift package at PARAKEET_PACKAGE.
---

# Media Transcript Ingester

Reusable acquisition workflow: **human-authored transcripts first**, Parakeet for everything else, always leave a manifest that shows what is missing.

## Why this order

**Tier 1 — human-authored transcripts** (publisher/human captions, Podcasting 2.0 transcripts, official subtitles). Genuinely better than ASR — especially for multilingual tango interviews (en/de/es/it) and vocabulary like cabeceo, milonga, cortina, tanda, orchestra and dancer names. Use them when they exist.

**Tier 2 — local Parakeet ASR for everything else.** Any video that only offers YouTube auto-generated captions gets Parakeet, not the captions.

**Not a tier — YouTube auto-generated captions.** Never accept them as a capture. Auto-captions corrupt exactly the proper nouns and specialist vocabulary these sources get cited for. Measured examples from a 2026-12-02 re-capture: "Buenos Aires" → "bua a re"; "Salsa version of El Choclo" → "salar version of el choclo"; "milonga" → "me longer"; "you lot" → "you lock". A downstream quote gate then flagged 5 claims as failures and they were "fixed" to match the garble — propagating caption corruption into the evidence base. If auto-captions are the only captions a video offers, that is the signal to download the audio and run Parakeet.

A spoken claim is **evidence of what was said**, not proof that the claim is true. Keep that distinction for any downstream knowledge work.

## Prerequisites

| Tool | Role |
|------|------|
| `yt-dlp` | YouTube (and YouTube-hosted) captions / optional audio |
| `ffmpeg` | Audio extract when needed (`brew install yt-dlp ffmpeg`) |
| Parakeet CLI | Local ASR for gaps — see `references/parakeet.md` |
| Python 3 | Bundled RSS / normalize / manifest scripts |

```bash
# Defaults to the Swift package bundled under this skill:
#   $SKILL_DIR/scripts/parakeet
export PARAKEET_PACKAGE="${PARAKEET_PACKAGE:-$SKILL_DIR/scripts/parakeet}"
# optional: export PARAKEET_MODEL_DIR=...
```

Skill scripts live next to this file under `scripts/` (including the Parakeet Swift package at `scripts/parakeet`). Resolve `SKILL_DIR` as the directory containing `SKILL.md`.

## Workflow

```
Input URL or local media
  → route by source type
  → retrieve existing transcripts
  → list gaps in working notes / partial manifest
  → download audio only for gaps → Parakeet
  → normalize each item (md + segments + metadata)
  → build_manifest.py (coverage SSOT)
```

### 1. Route the input

| Input | First path | Fallback |
|-------|------------|----------|
| YouTube video / playlist / channel | `scripts/fetch_youtube_subs.sh` — human captions only | Auto-only or missing captions → audio extract → Parakeet |
| Podcast RSS / Atom URL | `scripts/fetch_podcast_rss.py` | Enclosure audio → Parakeet |
| Local audio/video file or folder | — | Parakeet directly |

### 2. YouTube captions

```bash
mkdir -p "$OUT/raw-youtube" && cd "$OUT"
bash "$SKILL_DIR/scripts/fetch_youtube_subs.sh" "$OUT/raw-youtube" \
  "https://www.youtube.com/playlist?list=..."
```

Lang prefs default to `en.*,de.*,es.*,it.*`. The script writes `.vtt` + `.info.json` and does **not** download video by default. It fetches **human-authored captions only** (`--write-subs`); auto-generated captions are skipped unless you pass `--allow-auto` to probe which videos have them.

**Auto-captions caution:** a video whose only captions are YouTube auto-generated counts as *missing*. Auto-captions are never an accepted capture — their presence is the signal that Parakeet ASR is required for that video.

**Archive caution:** Do not append a video id to `--download-archive` until a human-caption or Parakeet transcript for that id exists. Otherwise caption-less videos stay skipped forever.

For items still missing captions:

```bash
bash "$SKILL_DIR/scripts/fetch_youtube_subs.sh" --audio-for-ids "$OUT/missing-ids.txt" \
  "$OUT/audio" "https://www.youtube.com/playlist?list=..."
# then Parakeet on $OUT/audio
```

### 3. Podcast RSS

```bash
python3 "$SKILL_DIR/scripts/fetch_podcast_rss.py" \
  --feed "https://example.com/podcast.xml" \
  --out "$OUT"
```

Downloads `podcast:transcript` files when present; writes `rss-episodes.json` listing episodes that need ASR (`needs_parakeet: true` + enclosure URL).

### 4. Parakeet for gaps only

```bash
swift run --package-path "$PARAKEET_PACKAGE" TangocynicParakeet \
  "$OUT/audio" "$OUT/parakeet-raw"
```

Skips outputs that already exist. Details: `references/parakeet.md`. **Do not** default to Whisper / faster-whisper while this skill is active.

### 4b. Timestamped speaker diarization (optional, all-local)

For multi-speaker recordings, produce a timestamped, speaker-labelled transcript with zero cloud dependencies — the vendored FluidAudio 0.12.4 (in `scripts/parakeet/.build/checkouts/`) ships an offline diarizer, and Parakeet's `ASRResult.tokenTimings` carries per-token times. Both run on Apple Silicon CoreML.

```bash
cd "$SKILL_DIR/scripts/diarize" && swift build -c release
swift run -c release DiarizeTool <audio.(m4a|wav)> <out.timed-diarized.md> [out.speakers.tsv]
```

**Output format (emitted natively by the tool):**

```
# Timestamped acoustic diarization — <file>.wav

ASR: Parakeet TDT v3 (local CoreML). Diarization: FluidAudio offline diarizer ...

**[00:19:10–00:20:11] 3:** Definitely, definitely. I think that there's a term
                        > in Italian that is massa critica. ...

**[00:20:11–00:20:40] 2:** ...
```

- 100-col word wrap with `>` continuation aligned under the label; blank line between turns.
- Orphan leading punctuation at a speaker switch (`. And so...`) is attached back to the previous turn automatically.
- One ASR + one diarization pass per run; a 45-min audio takes ~2–4 min.

**Identity mapping (manual, do not skip for quoting):**
- Cluster IDs are acoustic, not identities. Map them via each cluster's first transcribed words (printed to stderr at run end) + total-speech-time ranking.
- Quiet/variable audience mics are NOT separably clustered — they absorb into dominant clusters. Keep editorial (content-based) labels for those turns.
- The acoustic pass can CORRECT editorial mislabels — diff label vs cluster per turn and adjudicate before committing.

**Verification before committing (mandatory):**
1. Losslessness: whitespace-stripped char-diff of the diarized text vs the raw Parakeet txt. Expect equality except (a) dropped `<unk>` tokens, (b) minor ASR run-to-run variance if the raw txt came from an earlier ASR run (record any word substitution in the commit message).
2. If reformatting existing files, use `scripts/format_diarized.py` (idempotent; wraps, fixes orphan punctuation, never trust a non-idempotent formatter run twice without this check — a double pass once glued 8,633 `>` markers into text).

**readable.md regeneration:** for capture sets with per-item `readable.md`, rebuild the body from the timed-diarized file (title + Source header + an italic provenance note + the turn blocks). For human-caption VTT items (no audio), parse cue timestamps from the `.en.vtt` instead — never from auto-captions.

### 5. Normalize each item

Create one directory per item (`<stable-id>/`) with `raw/` holding the source transcript file, then:

```bash
python3 "$SKILL_DIR/scripts/normalize_transcript.py" \
  --raw "$ITEM/raw/captions.en.vtt" \
  --out-dir "$ITEM" \
  --metadata-extra '{"source_type":"youtube","source_url":"...","transcript_method":"youtube_manual"}'
```

Produces `readable.md`, `segments.jsonl`, `metadata.json`. Schema: `references/output-schema.md`.

`transcript_method` values: `youtube_manual` | `podcast_rss` | `parakeet`. Do **not** record `youtube_auto` — auto-generated captions are never an accepted capture; such items must be re-captured with `parakeet`.

### 6. Manifest (required)

```bash
python3 "$SKILL_DIR/scripts/build_manifest.py" --root "$OUT" --out "$OUT/manifest.json"
```

Never treat a run as complete without reading the manifest. Missing and error rows must stay visible.

## Output layout

```
<run-dir>/
  <item-id>/
    raw/
    readable.md
    segments.jsonl
    metadata.json
  manifest.json
```

Default `transcript_quality`: `unreviewed`.

## Quality checks (v1)

- Manifest counts: `with_transcript` / `missing` / `errors`
- Flag empty or near-empty body text
- Record language + method; do not auto-“fix” tango vocabulary in v1
- Prefer human captions over Parakeet when several exist; never accept auto-generated captions as either

## Out of scope

Claim extraction, vector indexes, speaker diarization, cloud STT, writing directly into TangoAtlas DB. Those are separate project skills/workers that consume this evidence pack.

## Quick checklist

1. Confirm `yt-dlp` (and Parakeet only if gaps expected)
2. Fetch existing transcripts
3. Fill gaps with Parakeet
4. Normalize all items
5. Build manifest and report coverage to the user
