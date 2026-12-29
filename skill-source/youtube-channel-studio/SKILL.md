---
name: youtube-channel-studio
description: Set up and design a YouTube channel in the owner's own brand. Use it for a new YouTube channel, channel settings, banner, profile picture, watermark, channel description, playlists or upload defaults, and for thumbnails, titles, descriptions and first comments, even if the person only says 'thumbnail', 'channel art' or 'start a YouTube channel'. Asks about the channel, colors, photo and settings first, then keeps everything in one consistent style.
---

# YouTube Channel Studio

Sets up a YouTube channel and designs everything on it in one look: banner, profile picture, watermark and thumbnails, plus the settings and words.

The look is fixed on purpose: dark grid background, soft glow, one accent color, Josefin Sans headlines, real photos and small app cards. Scripts draw it, so results do not drift from one session to the next. Your job is the thinking: which business, which photo, which words, which settings.

## 1. Always start with questions

A channel designed on guesses looks generic, so do not design or give settings before you know the owner.

Look for a saved profile: `profile/profile.json` in this folder, then `~/.config/youtube-channel-studio/profile.json`.

- **No profile:** ask the questions in `references/questions.md`. Ask rounds 1 and 2 for any design work. Add round 3 for a new channel or settings help. Then save the profile.
- **Profile found:** show it back in 3 or 4 lines (name, channel type, colors, picture) and ask one thing: "Is this still right, and what are we making today?" Ask only for what is missing or changed.

If the owner says "just make it", ask the three that matter most: what the channel is about, the brand color, and the picture. Choose the rest and say what you chose.

### Save the profile

Copy `assets/profile.example.json`, fill it in and leave out what they skipped. With only `accent` given, the scripts work out matching shades.

- For a photo of a person, remove the background and save a PNG with transparency as `portrait`. Do not change the face, body or skin.
- For a logo, save it as `logo` exactly as given.
- If this folder or the home folder is writable, save to one of the two paths above. In a chat app where files do not last, put the profile and pictures in this skill's `profile/` folder, package the whole folder as a `.skill` file and give it to the owner to save. That becomes their own version.

## 2. Choose the job

| They want | Do |
|---|---|
| A new channel | Section 3, then one sample thumbnail |
| Banner, profile picture, watermark | Section 3, only those images |
| Settings, description, playlists | `references/channel-setup.md`, filled in for them |
| Thumbnails | Section 4 |
| Title, description, comment | `references/channel-copy.md` |

## 3. Brand kit and channel setup

```bash
python3 <skill folder>/scripts/brand.py --profile <profile.json> --out brand
```

Open `brand/banner-check.png` yourself: is everything inside the red box, and readable in the phone strip? If the script prints `CHECK`, shorten the words or set `banner_name`.

Then read `references/channel-setup.md` and write the plan with its template, with every text ready to paste and a reason for each setting. Show the images and the plan together and wait for a yes.

## 4. Thumbnails

1. **Understand the business in the video.** Read `references/design-rules.md`. Look up the business, read its website, look at the video. If nothing can be found, say "I do not know this business" and work from the video's screens. Do this before choosing a picture.
2. **Pick style, side and words** for each video. Vary them from the neighbouring videos. State the choice in one line: business, photo idea, headline.
3. **Find the photo.** Search a free stock site for that exact work and view the best 3 or 4 at full size. If photos cannot be downloaded here, ask the owner for one or give search words.
4. **Write the spec** (`references/spec.md`) and render:

   ```bash
   python3 <skill folder>/scripts/render.py spec.json --profile <profile.json> --out thumbnails
   ```
5. **Look at `thumbnails/preview.png` yourself.** Clear in one second? Important part of the photo visible? Readable at phone size? Any brand names or private details? Fix and render again.
6. **Show the numbered preview** and wait. Use `--only name` to redo one. When several change, show the whole channel together with `"new": true` on the changed ones.

Missing packages: `pip install pillow numpy playwright`, and `python3 -m playwright install chromium` if no Chrome is found.

## 5. Publish

Only after the owner clearly says yes, and only what they approved. Upload in YouTube Studio, change nothing else, publish, then check the live page. For a thumbnail, check `https://i.ytimg.com/vi/VIDEO_ID/maxresdefault.jpg`. If there is no way to upload, hand over the files with the menu path for each.

The owner does these alone: passwords, codes, phone or ID verification, the made for kids answer, and accepting terms.

## 6. When the owner corrects something

Apply it now. If it is a lasting rule ("always", "never", "from now on"), offer to add it to `rules` in the profile. The same goes for a new service, color or photo.
