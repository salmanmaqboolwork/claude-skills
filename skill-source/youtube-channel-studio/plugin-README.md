# YouTube Channel Studio

A Claude skill that sets up a YouTube channel and designs everything on it in your own brand.

![Thumbnails in an orange brand](skills/youtube-channel-studio/examples/thumbnails-orange.jpg)

## What it does

- **Asks first.** Channel type, audience, colors, profile picture and the settings you want.
- **Brand kit.** Banner, profile picture and video watermark at YouTube's sizes, with a check for phone, computer and TV.
- **Channel setup.** Name, handle, description, links, keywords, upload defaults, comments, playlists and Home tab, ready to paste.
- **Thumbnails.** Studies the business in each video, then draws the thumbnail with a script, so the style stays the same.
- **Words.** Titles, descriptions and first comments.
- **Asks before publishing.** Nothing goes live without your yes.

One brand color is enough. The skill works out the matching shades and remembers your answers.

![Banner check](skills/youtube-channel-studio/examples/banner-orange.jpg)

## Install

### Claude app

1. Open **Customize** and choose **Add marketplace**.
2. Enter `salmanmaqboolwork/claude-skills`.
3. Install **youtube-channel-studio** from the list.

### Claude Code

```
/plugin marketplace add salmanmaqboolwork/claude-skills
/plugin install youtube-channel-studio@claude-skills
```

### Without a marketplace

Copy the skill folder yourself:

```bash
mkdir -p ~/.claude/skills
cp -r skills/youtube-channel-studio ~/.claude/skills/
```

Then install the Python packages the scripts use:

```bash
pip install pillow numpy playwright
python3 -m playwright install chromium
```

## Use it

Type `/youtube-channel-studio`, or say *"Help me start a YouTube channel"* or *"Make a thumbnail for my new video"*.

The scripts also work on their own:

```bash
python3 scripts/brand.py --profile profile.json --out brand
python3 scripts/render.py spec.json --profile profile.json --out thumbnails
```

The spec file is explained in [references/spec.md](skills/youtube-channel-studio/references/spec.md). Start your profile from [assets/profile.example.json](skills/youtube-channel-studio/assets/profile.example.json).

## Make it yours

Add your own rules under `rules` in your profile, or edit `references/design-rules.md`.

## Credits

- **Muhammad Salman Maqbool**: [maqminds.com](https://maqminds.com) · [LinkedIn](https://www.linkedin.com/in/muhammadsalmanmaqbool) · [YouTube](https://www.youtube.com/@salmanmaqbool35202) · salmanmaqbool35202@gmail.com
- Fonts and the hand photo are listed in [assets/CREDITS.md](skills/youtube-channel-studio/assets/CREDITS.md). Photos in `examples/` come from Unsplash.
- Code is under the MIT License.

Not affiliated with YouTube or Google.
