# CLAUDE.md

Guidance for Claude Code (and other coding agents) working in this repository.

Stackademy is a fictional online code academy built entirely from [Smarter](https://github.com/smarter-sh/smarter)
manifests: a complete example of governed AI applications that a company builds without code, and a teaching
platform for classrooms, bootcamps, corporate training and the tutorials on blog.smarter.sh. Every Smarter platform
loads this repository when it's set up (`manage.py initialize_platform`, which runs `manage.py load_from_github`).
`docs/Design.md` explains the design; read it before adding to Stackademy.

Detailed know-how lives in the Agent Skills under `skills/` (symlinked to `.claude/skills`). **Load
`stackademy-development` first for any change.** Its table says which narrower skill covers each kind of work.

## Hard rules

1. **Never run git write commands.** "Write a git commit" means print the command as text. Never run `git commit`,
   `git add`, `git mv`, `git reset`, `git push` or anything else that changes the index or history. Format and
   authorship are in `stackademy-git-commits`.
2. **This repository is public.** No API keys, tokens, account IDs, private hostnames or customer data. The
   passwords in its Secrets are published demonstration passwords, and nothing else may be.
3. **A merge to `main` reaches every platform.** A manifest must apply cleanly to a fresh platform, and depend only
   on resources in this repository, in smarter-sh/example-manifests, or on the platform's built-ins.
4. **Only `src/` holds manifests that a platform applies.** `src/core/` is the organization, `src/backoffice/` the
   departments, `src/frontoffice/` the student website. Everything else is listed in `.smarterignore`.
5. **Generated files are never edited by hand.** `data/backoffice.sql`, `data/backoffice-grants.txt`, `media/`,
   `src/core/users/`, `src/frontoffice/catalogs/` and `owners.yaml` come from `scripts/generate_backoffice.py` and
   `scripts/generate_files.py`. Change the generator, run it, commit both.
6. **Treat `scripts/create-course-database.sh` as code that runs on every platform's database server**, with its
   administrator's password. Change it only when asked.
7. **The pre-commit hooks are the standard**, and CI runs exactly them. Run `make check` before you finish.

## Repository map

| Path                    | Contents                                                                         |
| ----------------------- | -------------------------------------------------------------------------------- |
| `src/core/`             | Accounts, Users, Budgets, the demonstration password Secret                      |
| `src/backoffice/<dept>` | One folder per department (and `analytics/`), applied by its owner in its account |
| `src/frontoffice/`      | The student website's LLMClients, plugins, connections, Interviews, Catalog       |
| `data/`                 | The course database's SQL, and each database user's grants                        |
| `media/`                | The PDFs that the course files plugin serves                                      |
| `scripts/`              | `scripts.yaml`, the database script, and the generators                           |
| `docs/`                 | `Design.md`, and the blog tutorials' finished files in `tutorials/`               |
| `skills/`               | Agent Skills for working on this repository                                      |
| `tests/`                | Unit tests of the generators, and validation of every manifest                    |
| `owners.yaml`           | Who applies each folder of `src/backoffice/`, in which account                    |

## Common commands

```bash
make init                                       # once: venv/ with pre-commit, and the git hook
make check                                      # every hook on every file, as CI runs them
make test                                       # unit tests and manifest validation; needs SMARTER_API_KEY
venv/bin/python -I scripts/generate_backoffice.py --check   # generated files are current
make database                                   # load the course database into smarter-mariadb

# only the changed files (zsh doesn't word-split $FILES, so use xargs)
git diff --name-only | xargs venv/bin/pre-commit run --files
```
