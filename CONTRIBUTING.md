# Contributing

## Add a new skill

1. Create `plugins/<skill-name>/` with:
   - `.claude-plugin/plugin.json` (name, description, version, author, license)
   - `README.md` (what it does, install steps, what information to give it before starting)
   - `skills/<skill-name>/` with `SKILL.md` and its files
2. Add an entry to `.claude-plugin/marketplace.json` with `name`, `source` and `description`.
3. Add a row to the table in the root `README.md`.
4. Check the plugin and the marketplace:

   ```bash
   claude plugin validate --strict plugins/<skill-name>
   claude plugin validate --strict .
   ```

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
