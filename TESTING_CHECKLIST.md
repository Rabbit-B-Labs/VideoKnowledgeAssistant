# Testing Checklist

## Audio Test

- Open YouTube in Chrome.
- Play a video.
- Start app recording.
- Confirm user hears audio normally.
- Confirm app captures audio.
- Confirm `Transcript.md` updates when Faster-Whisper is available.

## Screenshot Test

- Click Screenshot.
- Confirm video pauses when extension is loaded.
- Confirm screenshot dialog opens.
- Enter title and notes.
- Click Save.
- Confirm video resumes.
- Confirm `Notes.md` updates.

## Optional Field Test

- Click Screenshot.
- Leave title blank.
- Leave notes blank.
- Click Save.
- Confirm screenshot still saves with a default filename.

## Bookmark Test

- Click Important.
- Confirm bookmark appears in `Notes.md`.
- Confirm bookmark appears in `Metadata.json`.

## Stop Session Test

- Click Stop Session.
- Confirm these files are finalized:
- `Transcript.md`
- `Notes.md`
- `Summary.md`
- `Metadata.json`

## Brave Test

- Load extension in Brave.
- Repeat screenshot pause/resume test.

