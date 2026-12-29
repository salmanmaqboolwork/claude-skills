# Claude Skills

Skills I built for Claude, shared so you can install them and make them your own.

Each skill is its own plugin in this repo. Install only the ones you want.

## Skills

| Skill | What it does | Give it before you start |
|---|---|---|
| [youtube-channel-studio](plugins/youtube-channel-studio/README.md) | Sets up a YouTube channel and designs its banner, profile picture, watermark, thumbnails, titles, descriptions and first comments in one brand style. | Channel type and audience, one brand color, your profile picture or logo, the name and one-line role, the links to show |

## Install

### Claude app

1. Open **Customize**, then **Add marketplace**.
2. Enter `salmanmaqboolwork/claude-skills`.
3. Install the skill you want from the list.

### Claude Code

```
/plugin marketplace add salmanmaqboolwork/claude-skills
/plugin install youtube-channel-studio@claude-skills
```

Replace `youtube-channel-studio` with another skill name from the table when more are added.

## Make a skill yours

Each skill asks for your details once and keeps them in a profile on your own machine. Nothing personal is stored in this repo. To change the look, edit the skill's `references/` files or add your own rules to the profile.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) to add a skill or to report a problem. Each skill lives in `plugins/<skill-name>/`. Run `python3 scripts/build.py` to check it and package the `.skill` file.

## About

Made by **Muhammad Salman Maqbool**

- Website: [maqminds.com](https://maqminds.com)
- LinkedIn: [linkedin.com/in/muhammadsalmanmaqbool](https://www.linkedin.com/in/muhammadsalmanmaqbool)
- YouTube: [@salmanmaqbool35202](https://www.youtube.com/@salmanmaqbool35202)
- Email: salmanmaqbool35202@gmail.com

Licensed under the [MIT License](LICENSE). Not affiliated with YouTube, Google or Anthropic.
