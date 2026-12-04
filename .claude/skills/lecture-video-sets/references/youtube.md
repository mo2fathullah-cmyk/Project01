# YouTube upload (Composio, his channel)

Composio is signed in for the session (see `composio --help`). Every week series gets its own playlist;
never put a week into another week's playlist.

## Upload one set

meta.json (write it in the scratchpad):
```json
{"title": "Week 9 - Part 05: Integrated Case: Redesign an Enclosure",
 "description": "Week 9 - Part 05: ...\nMMJ46102 Design for Sustainability · Week 9 · <week topic> · Universiti Malaysia Perlis (UniMAP)\n\nIn this part:\n• ...\n• Pause & Try: ...\n\nNext: Week 9 - Part 06 · ...\n\nNarration uses an AI clone of the lecturer's own voice.",
 "categoryId": "27", "privacyStatus": "unlisted",
 "tags": ["...", "design for sustainability", "MMJ46102", "UniMAP", "engineering education"]}
```
```bash
composio execute YOUTUBE_MULTIPART_UPLOAD_VIDEO --file final/<name>_1280x720.mp4 -d - < meta.json
composio execute YOUTUBE_ADD_VIDEO_TO_PLAYLIST -d '{"playlistId":"<PL...>","videoId":"<id>"}'
```
New playlist: search `composio search "create youtube playlist"`; check existing ones with
`YOUTUBE_LIST_USER_PLAYLISTS` and their contents with `YOUTUBE_LIST_PLAYLIST_ITEMS`.

## Daily quota

Uploads cost a lot of quota; after ~4–5 uploads a day, playlist inserts and list calls fail with
`quotaExceeded` (the upload itself usually still succeeds). Then:
- write the row in PUBLISHED.md with "(playlist add pending: YouTube daily quota)";
- set a scheduled task for the next day (quota resets at midnight Pacific ≈ 3–4 pm Malaysia) that adds
  every pending row to the playlist, removes the "pending" note, and reports to him.

## Records

`<series>/PUBLISHED.md`: `| W9-n | Week 9 - Part 0n: <topic> | final/<file>.mp4 | https://youtu.be/<id> |`
and the MASTERPLAN status column: `done m:ss · youtu.be/<id>`. The deck builder reads PUBLISHED.md.
