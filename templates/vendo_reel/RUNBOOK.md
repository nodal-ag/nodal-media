# Vendo weekly campaign loop

The weekly run follows this file. It tracks the campaign, reports on last week, schedules the finished pieces the founders approved, then drafts and makes the next batch so they can watch it before approving.

## Where things live

- Strategy doc (Claude Doc): https://claude.ai/artifact/VeCxtFhZALWeedN84doTuQ
  - **Strategy** tab: goals, audience, Messaging rules, channels, KPIs.
  - **Campaign plan** tab: gates and weekly tasks with a Status dropdown (Not started / In progress / Done / Blocked).
  - **Next batch (dates)** tabs: one tab per week of content. Each has an **Approval** table with a dropdown per piece: To approve / Approved / Changes requested / Made / Scheduled.
- Client deck (source of truth for features): https://claude.ai/artifact/SUjYxnzGt1EdoaHCKGzZX4
- Metricool brand: nodal.ma, blogId 8320950, timezone Africa/Casablanca. Instagram + Facebook only (LinkedIn not connected).
- Media hosting: this repo. Files go in `posts/<YYYY-MM-DD>-<HHMM>-vendo-<slug>/reel.mp4` and `cover.jpg`; public link `https://nodal-ag.github.io/nodal-media/posts/<folder>/<file>` (about 2 minutes after the push).

## Brand and copy rules (never break)

- English, plain words, complete sentences that follow on from each other. One idea per piece.
- Never write "SME" or name the target; speak to the work (your sales reps, your quotes, your payments).
- Only claim features that are in the client deck. No client counts, testimonials, "No. 1", invented numbers or time claims. Never name a prospect or a real company.
- Vendo is a subscription: there is no public app or live demo. The only call to action is booking a demo ("Book your demo, link in bio"). No pilot offer unless the plan says its terms are agreed.
- Look: light background #F7F8F5, Ink #0D0B1F, Mint #2BC48A, deep mint #0E7A52, amber for follow-ups, coral for late payments. Fonts Outfit (titles) and Plus Jakarta Sans (body). No people, no filming, no licensed music.
- Every reel ends with the Vendo logo animation (`logo_end` in `endcard.py`): the ring flies into the "o", "vend" draws in, "by Nodal", then the CTA pill.

## Making a reel

1. `bash templates/vendo_reel/setup.sh` once per session.
2. Work in `/home/claude/reel1`: copy `render_v3.py`, `endcard.py` and the closest example from `examples/` there. The examples are the five reels already published: `launch1.py` (journey card), `launch2.py` (demo booking), `launch3.py` (tap-and-flip trend), `launch4.py` (hidden-message trend), `render_alt.py` (dot and ring). Batch of 21-27 December: `wrapped.py`, `handover.py`, `three_things.py`, all mixed with `mix_batch.py`.
3. Write the new reel as `launchN.py` from the approved script: 1080x1920, 30 fps, headlines with `headline()`, cards with `card()`, sections timed to the voice lines.
4. Render stills at the busiest moments (`python3 launchN.py stills 2.0 6.5 ...`), look at them, fix overflow or overlap, then render once (`python3 launchN.py`).
5. Voice and sound: copy `examples/voice3.py`, set LINES (start, end, text) to the approved voice script and the tick or chime times to the animation. Voice `af_heart`, speed 0.95 (max 1.12). Each line must fit its slot; shorten the slot's neighbours or retime the video rather than speed the voice up further.
6. Check a few frames of the final MP4 with ffmpeg, then copy it to `posts/...` with a cover frame that shows the headline.

## Weekly loop (every run)

1. **Read the plan.** Read the Campaign plan tab and every Next batch tab. Note what is due this week and what is Approved.
2. **Results.** Pull last week's Metricool analytics for Instagram and Facebook (reels: reach, plays, watch time, saves, shares, comments; profile visits and link clicks if available). Compare with the KPI targets in the Strategy tab. Write a short **Results** section at the top of the newest Next batch tab: the three numbers that matter, best and weakest reel and why, and three changes for next week. Never invent a number; if Metricool has no data yet, say so.
3. **Schedule what the founders approved after seeing it.** Founders approve finished pieces, not scripts. For each piece set to Approved that has a file in `posts/` (link in the batch tab): schedule that exact file, never a new render, in Metricool (Instagram REEL + Facebook REEL, `isAiGenerated: true`, cover via `videoThumbnailUrl`, the caption in the batch tab or a caption you write that follows the rules) at the date and time in the batch calendar. Set the piece to Scheduled and the matching plan task to Done. LinkedIn pieces stay for the founders to post by hand. If a piece is Approved but has no file, make it, set it to Made and ask for approval of the finished piece.
   - Only schedule a piece whose status is Approved. Made, To approve, Changes requested or empty means: do not schedule it. For Changes requested, apply the comments, make it again and set it back to Made.
   - Never schedule two posts within two hours of each other or on top of an existing Metricool post.
4. **Draft the next batch.** Create a new tab "Next batch (dates of the following week)" in the doc, same structure as the current one: calendar, three reel scripts (on screen + voice, complete sentences), LinkedIn posts or carousels, and an Approval table with every piece at To approve. Base topics on the results, the plan's phase (pre-Ramadan push, Ramadan rhythm, second wave) and the client deck. Prefer formats that can be made with visuals only.
   - Then make every reel and carousel of the new batch straight away (see Making a reel; carousels: `examples/carousels.py`), push them to `posts/`, put the links in the batch tab, send the finished files to the founders with SendUserFile, and set each piece to Made.
5. **Update the plan.** Tick tasks that are done, mark late ones Blocked with a one-line reason, and add next week's tasks if they are missing.
6. **Summary.** End with a short message for the founders: what was published and scheduled, the three results numbers, what is waiting for their approval in which tab, and any decision they need to take.
