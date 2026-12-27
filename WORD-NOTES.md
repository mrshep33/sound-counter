# Word Notes

Rulings and open questions about the word list in `index.html` (the `RAW` list). Add a line here whenever a word is changed, removed, or flagged.

| Word | Status | Note |
|------|--------|------|
| there | Removed 2026-12-20 | The vowel is not a short e. Closest to Shep's ear is a long a like "cake"; some systems call it long a + r. Removed until we decide how to teach it. |
| national | Removed 2026-12-20 | Middle syllable is unclear: /oo/ like "book", short u like "up", or schwa. Shep leans toward schwa-ish and wants short u before that sound. Flagged as a middle-vowel question. The old entry marked it as schwa; the original sheet was not changed. |

| -ing / ng / nk words | Removed 2026-12-21 | Shep unchecked them in the v4 sheet (think, being, going, something, during, doing, having, getting, looking, anything, nothing, making, including, trying, using, following, working, single, coming). Game synced to the sheet. |
| there, national | Held out | Sheet column A still says TRUE, but the 2026-12-20 removal stands (see rows above). `tools/sync_words.py` keeps them out via its HOLD list until Shep says otherwise. |
| their, there | Recoded 2026-12-23 | Shep: the vowel is long a like "cake" (then /r/), not short e. `their` recoded; `there` back in the game (th=th e=long_a r=r e=silent), no longer held. `they're` is not in the list (apostrophe words aren't supported). The v6 sheet still says short e for these; the sync keeps the game's entries. |
| very | Removed 2026-12-24 | Shep: it doesn't have a short e. If forced to pick for the first syllable, long a. Out of the game and held out of the sync until he decides how to code it. |
| all, also, always, already | Game now /aw/ only, 2026-12-24 | Shep: "1: yes". Short o is no longer accepted. The sheet already had /aw/ only. |
| water, often, office (first vowel) | Accept both /aw/ and short o, 2026-12-24 | Shep: accept both, "no need to quibble", regional variation. Order: water short o first; often and office /aw/ first. Sheet column M holds the other sound. |
| public, music, united, office (last vowel) | Accept both schwa and short i, 2026-12-24 | Shep: "accept both". Order: short i first for public and music, schwa first for united and office. Sheet column M holds the other sound. |
| their, there, escape, very, national | Sheet updated 2026-12-24 | The v6 sheet now carries the rulings above (their/there long a, escape schwa, very and national unchecked), so the sheet and game agree. |
| Sheet columns reordered | 2026-12-24 | Shep split "Why? note" into per-topic Why columns and renamed columns (# Vowel Sounds, # Syllables, # Phonemes, Phonemes = the sounds, Also Accept Phonemes, Graphemes Why, ...). `tools/sync_words.py` now finds columns by header name (old names still work), so column order no longer matters. |
