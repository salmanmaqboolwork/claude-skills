# Contributing

## How the repo is organised

- `plugins/<skill-name>/` is the only place you edit a skill. Each plugin folder is the source.
- `.claude-plugin/marketplace.json` lists the plugins. Edit it by hand.
- `scripts/build.py` checks every plugin, validates the repo, and packages each skill as `dist/<skill-name>.skill`. It never edits `plugins/`.
- `dist/` is git-ignored. Its `.skill` file is for people who install the skill as a file in the Claude app.

## Add a new skill

1. Create `plugins/<skill-name>/` with:
   - `.claude-plugin/plugin.json`: name (must match the folder name), description, version, author, license
   - `README.md`: the plugin page (install steps, what information to give it before starting)
   - `skills/<skill-name>/` with `SKILL.md` and its other files (`references/`, `scripts/`, `assets/`, `examples/`, and a `README.md` if you want one inside the skill)
2. Add an entry for it to `.claude-plugin/marketplace.json`, with `name`, `source` (`./plugins/<skill-name>`), `description` and `version`.
3. Build and validate:

   ```bash
   python3 scripts/build.py
   ```

   The script stops with an error if the marketplace does not list every plugin, or if `claude plugin validate --strict` fails.
4. Add a row to the table in the root `README.md`.
5. Run the privacy check below, then commit `plugins/`, `.claude-plugin/` and `README.md`. Do not commit `dist/`.

## Privacy check (required before every commit)

Skills here are public. Before committing, make sure there is no:

- personal email address, phone number, home address or ID
- private file path such as `/Users/...`
- client, employer or customer name, logo, revenue or private link
- private profile, portrait or channel data

The only personal details allowed are the author credit lines in the root README, the plugin README, `LICENSE` and the manifests.

Keep personal settings in the user's own profile file, which is ignored by git (see `.gitignore`).

## Report a problem

Open an issue on GitHub with the skill name, what you asked, what happened and what you expected.
