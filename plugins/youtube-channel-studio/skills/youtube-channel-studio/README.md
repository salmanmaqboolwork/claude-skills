# YouTube Channel Studio

A Claude skill that sets up a YouTube channel and designs everything on it in your own brand.

![Thumbnails in an orange brand](examples/thumbnails-orange.jpg)

## What it does

- **Asks first.** What kind of channel, who should watch, your colors, your profile picture and the settings you want.
- **Brand kit.** Banner, profile picture and video watermark at YouTube's sizes, with a check for phone, computer and TV.
- **Channel setup.** Name, handle, description, links, keywords, upload defaults, comments, playlists and Home tab, ready to paste.
- **Thumbnails.** Studies the business in each video, then draws the thumbnail with a script, so the style stays the same.
- **Words.** Titles, descriptions and first comments.
- **Asks before publishing.** Nothing goes live without your yes.

One brand color is enough. The skill works out the matching shades and remembers your answers.

![Banner check](examples/banner-orange.jpg)

## Install

**Claude Code**

```bash
mkdir -p ~/.claude/skills
cp -r youtube-channel-studio ~/.claude/skills/
pip install pillow numpy playwright
python3 -m playwright install chromium
```

**Claude app:** add `youtube-channel-studio.skill` where you manage your skills.

Then type `/youtube-channel-studio`, or say *"Help me start a YouTube channel"* or *"Make a thumbnail for my new video"*.

## Use the scripts on their own

```bash
python3 scripts/brand.py --profile profile.json --out brand
python3 scripts/render.py spec.json --profile profile.json --out thumbnails
```

The spec file is explained in [references/spec.md](references/spec.md). Start your profile from [assets/profile.example.json](assets/profile.example.json).

## Make it yours

Add your own rules under `rules` in your profile, or edit `references/design-rules.md`.

## Credits

Made by **Muhammad Salman Maqbool**: [maqminds.com](https://maqminds.com) · [LinkedIn](https://www.linkedin.com/in/muhammadsalmanmaqbool) · [YouTube](https://www.youtube.com/@salmanmaqbool35202) · salmanmaqbool35202@gmail.com. Fonts and the hand photo are listed in [assets/CREDITS.md](assets/CREDITS.md). Code is under the MIT License. Photos in `examples/` come from Unsplash.

Not affiliated with YouTube or Google.
