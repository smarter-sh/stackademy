---
name: stackademy-authoring
description: Use when adding, changing, moving, renaming or removing a Smarter manifest in smarter-sh/stackademy (an LLMClient, plugin, connection, Secret, Interview, Catalog, Guardrail, Orchestrator, Budget, Account or User under src/). Covers choosing between src/core, src/backoffice and src/frontoffice, folder names, ownership in owners.yaml, sharing, the pre-commit schema hooks, templates, and what a rename does on platforms.
---

# Stackademy Authoring

## Where a manifest goes

Decide who in the company uses the resource. That decides its folder, its owner and its account.

| Who uses it                     | Folder                         | Applied by                                  |
| ------------------------------- | ------------------------------ | ------------------------------------------- |
| Everyone: accounts, people, money | `src/core/<kind>/`           | the platform's own user                     |
| One department's employees      | `src/backoffice/<dept>/<kind>/` | the department's head, per `owners.yaml`   |
| A department's credentials      | `src/backoffice/<dept>/connections/` | the head of IT, in the department's account |
| The data analyst                | `src/backoffice/analytics/<kind>/` | the platform's own user                |
| Students, on the website        | `src/frontoffice/<kind>/`      | the platform's own user                     |

Kind folders are plural and kebab-case: `llm-clients/`, `plugins/`, `connections/`, `secrets/`, `interviews/`,
`catalogs/`, `guardrails/`, `orchestrators/`, `budgets/`. In `src/frontoffice/`, plugins and connections have a
subfolder per type (`plugins/sql/`, `plugins/api/`, `connections/sql/`).

A new department means a new account in `src/core/accounts/`, its employees and owner in
`scripts/generate_backoffice.py` (which writes `owners.yaml` and `src/core/users/`), and its folder here.

## Writing it

1. Copy a manifest of the same kind from the same part of the company, and keep the shape of its header comment
   (what it is, what it needs, a documentation link), tags and annotations.
2. Use the platform's schema for the fields: `../smarter/smarter/smarter/apps/backoffice/api/v1/contract/sam/<Kind>.schema.json`.
   Never invent a field.
3. A resource is private to its account unless `spec.sharing` says otherwise. Share what other accounts or
   Orchestrators must see, and nothing more; a department's salaries must stay in HR.
4. A credential is a Secret, named in the manifest, never a value. Stackademy's published demonstration passwords
   are the only values allowed in this public repository.
5. `*.yaml.tpl` files are filled in with the platform's scheme and domain when they're applied.

## Checking it

`.pre-commit-config.yaml` validates each kind by path, with one `check-jsonschema` hook per kind. A manifest in a
new folder needs its pattern added there, or it goes unchecked. Then `make check`, and `make test` with a
`SMARTER_API_KEY` to validate on a platform.

## Moving, renaming and removing

- Moving a file only changes its `smarter.sh/source-path` annotation, unless it moves to a folder with another
  owner in `owners.yaml`, which changes who owns the resource on a fresh platform.
- Renaming `metadata.name`, or removing a manifest, leaves the old resource on every existing platform: Smarter
  never deletes on load. Mention it in the commit, so that it can be retired.
- Search the README, `docs/`, the tutorials in `docs/tutorials/`, and `../smarter/docs/source` for the old path or
  name, and update every link.
