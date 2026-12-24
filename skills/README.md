# Agent Skills for Stackademy

This folder holds the [Agent Skills](https://agentskills.io/specification) for working on this repository with an
AI coding agent such as Claude Code. This README is written for people.

A skill is a folder of written know-how that an agent loads only when a task needs it. Each one contains a
`SKILL.md` file. These skills are developer tooling, like the `Makefile` and `.pre-commit-config.yaml`. They
aren't manifests, and Smarter never loads them: `.smarterignore` lists this folder.

They follow the skills of [smarter-sh/smarter](https://github.com/smarter-sh/smarter/tree/main/skills), whose
README explains the format, the security considerations and when to add a skill, at more length.

## What's here

Start with `stackademy-development`. It sets out the rules that apply to every change, and says which narrower
skill to load for each kind of task.

| Skill                    | Use it when                                                                     |
| ------------------------ | ------------------------------------------------------------------------------- |
| `stackademy-development` | You're making any change. Start here.                                           |
| `stackademy-authoring`   | You're adding, changing, moving or removing a manifest in `src/`.               |
| `stackademy-data`        | You're changing the course database, the back office, or the files in `media/`. |
| `stackademy-git-commits` | You've been asked to write a commit message.                                    |

## Claude Code

Claude Code looks for a project's skills in `.claude/skills/`, not in a top-level `skills/` folder. This
repository connects the two with a committed symlink, created with:

```bash
# from the repository root
mkdir -p .claude
ln -s ../skills .claude/skills
```

If the symlink breaks, for example on a Windows checkout without symlink support, Claude Code silently stops
seeing the skills. `CLAUDE.md`, at the repository root, is what Claude Code reads at the start of every session.

## Adding or changing a skill

- Name the folder `stackademy-<topic>`, and set the frontmatter `name` to the same value.
- Write the `description` as "Use when ...", naming the situations that should trigger it.
- Keep `SKILL.md` short. Point to real files rather than copying them, because copies go stale.
- Explain _why_ a rule exists, so an agent can handle the cases you didn't list.
- Add it to the table above, and to the index in `stackademy-development/SKILL.md`.
- No secrets, hostnames or account IDs: this repository is public.

**Review a change to this folder as carefully as a change to CI.** An agent follows a skill's instructions, often
without asking, so a hidden instruction is a prompt injection risk for the next contributor.
