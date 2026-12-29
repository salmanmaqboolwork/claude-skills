# Contributing

## How the repo is organised

- `skill-source/<skill-name>/` is the only place you edit a skill.
- `scripts/build.py` generates everything else from it: `plugins/`, `.claude-plugin/marketplace.json` and `dist/<skill-name>.skill`. Never edit those by hand.
- `dist/` is git-ignored. Its `.skill` file is for people who install the skill as a file in the Claude app.

## Add a new skill

1. Create `skill-source/<skill-name>/` with:
   - `plugin.json`: name (must match the folder name), description, version, author, license
   - `plugin-README.md`: the README shown on the plugin page (install steps, what information to give it)
   - `SKILL.md` and its other files (`references/`, `scripts/`, `assets/`, `examples/`, and a `README.md` if you want one inside the skill)
2. Add the marketplace's own name, owner and description in `skill-source/marketplace.json` only if you need to change them. New skills are picked up automatically.
3. Build and validate:

   ```bash
   python3 scripts/build.py
   ```

   The script stops with an error if `claude plugin validate --strict` fails.
4. Add a row to the table in the root `README.md`.
5. Run the privacy check below, then commit `skill-source/`, `plugins/`, `.claude-plugin/` and `README.md`. Do not commit `dist/`.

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
