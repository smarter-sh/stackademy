---
name: stackademy-git-commits
description: Use whenever the user asks you to "write a git commit" (or a commit message, or the git add) in the smarter-sh/stackademy repository. Covers the never-execute rule, authorship, the multiple -m command format, conventional-commit types and scopes for Stackademy, and how thorough the body must be.
---

# Stackademy Git Commits

Same rules as smarter-sh/smarter's `smarter-git-commits` skill (`../smarter/skills/smarter-git-commits/`), with
the types and scopes of this repository. `git log` here has good examples.

## The rule: write, never execute

"Write a git commit", in any wording or tone, means **output the command as text**. Never run `git commit`,
`git add`, `git mv`, `git rm`, `git reset`, `git restore --staged`, `git push`, `git tag`, `git stash`, or any
other git command that writes. Read-only commands (`git status`, `git diff`, `git log`) are fine. Don't volunteer
commit messages.

## Authorship

You are the author; Lawrence McDaniel is the co-author.

```console
git commit --author="Claude <noreply@anthropic.com>" \
  -m "<type>(<scope>): <subject>" \
  -m "<body paragraph>" \
  -m "<body paragraph or bullet list>" \
  -m "Co-authored-by: Lawrence McDaniel <lpm0073@gmail.com>"
```

- One `-m` per paragraph. No heredoc, no `-F`, no `git add` in the same block.
- No backticks, `$` or `!` inside the double quotes: the user's shell is zsh, where `!` is history expansion and
  aborts the command. Reword instead.
- Never write a CI skip instruction anywhere in the message, even to describe one: GitHub then runs no checks.
- When asked for the `git add` too, write it as a separate code block, built from the current `git status`. Moved
  files appear as a deletion and an addition: add both paths, or `git add -A <folders>`.

## Subject line

`<type>(<scope>): <subject>`, imperative, lower case, no trailing period, **72 characters or fewer** in total.
Measure it: `printf %s "<header>" | wc -c`.

- **type:** `feat` (a new resource or capability for Stackademy), `fix` (a manifest or script that was broken),
  `refactor` (a move or rename with no change in behavior), `docs` (README, `docs/`, skills, CLAUDE.md), `ci`
  (workflows, `.pre-commit-config.yaml`), `build` (`Makefile`, `requirements.txt`), `test`, `chore`.
- **scope:** the part of the company, `core`, `backoffice`, `frontoffice` or a department (`hr`, `accounting`,
  `content`, `admissions`, `executive`, `it`, `analytics`), or `data`, `media`, `scripts`, `tutorials`, `skills`.
  Omit it for repository-wide changes.

## Body

Written for a reviewer with no context, six months from now: the problem or motivation first, then one short
paragraph per file or group of files with what changed and why, then the status (which checks pass, whether it
was loaded on a platform, and any follow-up, such as a renamed resource that existing platforms still have).

## Before writing

1. `git status` and `git diff --stat`, so the message describes the working tree, not your memory of it.
2. Measure the header with `wc -c`.
3. Start your reply with a one-line `Written for:` note naming the audience.
