---
name: stackademy-development
description: Start here for any change to the smarter-sh/stackademy repository (Stackademy, the fictional code academy built from Smarter manifests, which every Smarter platform loads when it's set up). Gives the rules, the layout (src/core, src/backoffice, src/frontoffice, data, media, scripts, docs), how platforms load the repository, the checks, and an index of the narrower stackademy-* skills.
---

# Stackademy Development

Stackademy is data, not an application: Smarter manifests in `src/`, the SQL and files that its resources read in
`data/` and `media/`, and the scripts that create and generate them in `scripts/`. `CLAUDE.md` has the hard rules;
`docs/Design.md` explains the design. Read both before a change of any size.

## Which skill to load

| Task                                                              | Skill                    |
| ----------------------------------------------------------------- | ------------------------ |
| Add, change, move or remove a manifest in `src/`                  | `stackademy-authoring`   |
| Change the course database, the back office, users, or `media/`   | `stackademy-data`        |
| Write a commit message                                            | `stackademy-git-commits` |

For anything about Smarter itself (a kind's fields, how `load_from_github` behaves), the platform is the source of
truth: a checkout of smarter-sh/smarter usually sits next to this one, at `../smarter`.

## How platforms use this repository

`manage.py initialize_platform` runs `manage.py load_from_github` on `main` at every deployment. It runs the `pre`
scripts in `scripts/scripts.yaml` (the course database), finds every YAML file whose `apiVersion` starts with
`smarter.sh/` outside hidden folders and the folders in `.smarterignore` (so only `src/`), applies them in the
order of their kinds' dependencies, each as its folder's owner in `owners.yaml`, then runs the `post` scripts.

What follows from it:

- **A merge to `main` reaches every platform.** There is no release step.
- **Applying never deletes.** Moving or renaming a manifest's file only changes its `smarter.sh/source-path`
  annotation. Renaming a resource (`metadata.name`) leaves the old one on every platform.
- **The folder decides the owner.** A manifest under a folder that `owners.yaml` lists is applied by that user, in
  that account. Moving a manifest between folders can change who owns it.
- **The path decides the schema check.** `.pre-commit-config.yaml` picks each kind's JSON Schema by path, so a
  manifest in an unexpected folder is never validated.

## The checks

- `make check`: every pre-commit hook on every file, exactly as the Checks workflow runs them.
- `make test`: the generators' unit tests, and every manifest validated by a Smarter platform. It needs a
  Smarter api key in `SMARTER_API_KEY`, and fails without one; the generators' tests alone run with
  `venv/bin/python -m unittest tests.test_generate_backoffice tests.test_generate_files`.
- `venv/bin/python -I scripts/generate_backoffice.py --check`: the generated files are current.

Run `make init` once if `venv/` is missing.

## Finishing a change

Say what changed, what you checked, and what you skipped. Update the README where the change's part of the company
is described, and `docs/Design.md` if the layout or a convention changed.
