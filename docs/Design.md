# Stackademy: design

Stackademy is a fictional online code academy, built entirely from [Smarter](https://smarter.sh) manifests. It
serves two purposes. It is a complete, realistic example of governed, production AI applications that a company
builds without code: assistants for its students and its employees, over its own private data, with accounts,
budgets, guardrails and ownership. And it is a teaching platform: instructors use it in classrooms, bootcamps and
corporate training, and the tutorials on [blog.smarter.sh](https://blog.smarter.sh/category/tutorials/) build
parts of it step by step. Every Smarter platform loads it when it's set up, so a student who signs in finds it
already there.

This document explains how the repository is organized, and why, for anyone who adds to it. The
[README](../README.md) is the guided tour for a first-time reader.

## Why a fictional company

No AI model has ever heard of Stackademy, because it doesn't exist. Ask any chatbot about its courses, and it
can't answer. Ask Stanley, Stackademy's course advisor, and it answers from Stackademy's database. That difference
is the lesson: an AI application is valuable because of the private data and tools that it's given, and the
student sees the model reach for them.

The company is shaped like a real one, so that every Smarter feature has a reason to exist in it. A student
website needs advisors, enrollment and a budget. Departments need assistants over records that other departments
mustn't see. Executives need totals, but no one's salary. Each new Smarter feature is demonstrated by giving
Stackademy a need for it, never by an example that stands alone.

## The layout

```text
src/            the manifests that a platform applies, and nothing else
  core/         the organization: accounts, users, budgets, shared secrets
  backoffice/   what the employees use: one folder per department, and the data analyst
  frontoffice/  what the students use: the website's assistants, tools, connections and secrets
data/           the course database's SQL, and each database user's grants
media/          the files that resources hand out: syllabi and cheat sheets, as PDFs
scripts/        the scripts that a platform runs, and the generators of data/ and media/
docs/           this document, and the finished files of the blog's tutorials
skills/         Agent Skills for working on this repository with an AI coding agent
tests/          the unit tests of scripts/, and the validation of every manifest
```

### `src/`: only manifests, grouped by who they serve

The three folders under `src/` follow the same split as Smarter's own Django apps: `core`, `backoffice` and
`frontoffice`. A manifest belongs to the people it serves, which also decides who owns it and who may read it.

- **`core/`** is what everything else depends on: the six accounts (`accounts/`), the ten employees who may sign
  in (`users/`), the AI budgets (`budgets/`), and the demonstration users' password (`secrets/`). Nothing in it
  is used by students or employees directly.
- **`backoffice/`** holds one folder per department: `executive/`, `it/`, `hr/`, `accounting/`, `content/` and
  `admissions/`, each with the kinds it needs (`connections/`, `plugins/`, `llm-clients/`, `guardrails/`,
  `orchestrators/`), and `analytics/`, the data analyst. A department's folder is applied by its head, in its own
  account (see [Ownership](#ownership)).
- **`frontoffice/`** is the student website: course advisors, enrollment, office hours, the learning path survey,
  the placement quizzes and the study tutor, with their tools, connections, Catalog, Interviews and Secrets. The
  platform's own user applies it.

Inside each, folders are named for the kind, in the plural (`llm-clients/`, `plugins/sql/`, `connections/api/`).
The folders are only for people: a platform applies the manifests in the order of their kinds' dependencies, not
folder order. The pre-commit hooks, however, select the JSON Schema to validate a file against by its path (see
`.pre-commit-config.yaml`), so a manifest in an unexpected folder goes unchecked.

### `data/` and `media/`: what the resources read

Some resources need more than a manifest. Stackademy's SQL tools query a real MariaDB database, `stackademy`,
and its file library hands out real PDFs.

- **`data/`** holds the SQL that creates the database: `stackademy.sql`, the course catalogue that students see,
  and `backoffice.sql`, the departments' records. `backoffice-grants.txt` lists the tables that each
  department's read-only database user may read. The database itself enforces who sees what: HR's user may read
  salaries, and no other user may.
- **`media/`** holds the course files: a syllabus of each course, in `syllabi/`, and the Python, SQL and Git
  cheat sheets, in `handouts/`. The `stackademy_course_files` FileLibraryPlugin serves them, after a platform
  operator copies `media/` to the platform's bucket.

Neither is typed by hand. `scripts/generate_backoffice.py` generates the back office, with a fixed random seed, so
that a question such as _"What was the tuition revenue in Q3?"_ has the same answer for as long as the data is
unchanged, and the tutorials and the courses can rely on it. It writes `data/backoffice.sql`,
`data/backoffice-grants.txt`, the User manifests in `src/core/users/`, the course Catalog in
`src/frontoffice/catalogs/` and `owners.yaml`, from one model of the company, so they never disagree.
`scripts/generate_files.py` writes `media/` from the same SQL. Change a generator, run it, and commit its output.
The checks fail when the committed output is out of date.

### `scripts/`: what a platform runs

`scripts/scripts.yaml` lists the scripts that a platform runs when it loads this repository, each either before
the manifests are applied (`pre`) or after (`post`). Stackademy has one: `create-course-database.sh`, which
creates the database from `data/` before the SqlConnections that connect to it are applied. It runs with the
platform's database administrator's credentials, from the repository's root, so treat a change to it as a change
to every platform's database server.

### `docs/`, `skills/`, and what a platform ignores

`.smarterignore` lists every folder but `src/`, so a platform applies only `src/`. The finished files of the
blog's tutorials, in `docs/tutorials/`, are manifests too, but a platform that already had them would spoil the
tutorial for its reader. The tests still validate them, so the tutorials keep working as Smarter changes.

## How a platform loads the repository

`manage.py initialize_platform` in smarter-sh/smarter runs `manage.py load_from_github` on this repository's
`main` branch at every deployment. It runs the `pre` scripts, finds every YAML file whose `apiVersion` starts with
`smarter.sh/` outside the ignored folders, fills in the templates (`*.yaml.tpl`), applies the manifests in
dependency order, each as its folder's owner, deploys the LLMClients that should be deployed, then runs the `post`
scripts. Each manifest records its file in the `smarter.sh/source-path` annotation.

Two consequences follow. A merge to `main` reaches every platform at its next deployment, so a manifest must apply
cleanly to a fresh platform. And applying never deletes: a resource whose manifest is removed or renamed stays on
existing platforms until Smarter retires it.

## Ownership

Stackademy's accounts form a tree, as the company does: Stackademy Corp at the root, and IT, HR, Accounting,
Course Content and Admissions under it. `owners.yaml`, at the repository's root, says which user applies, and so
owns, each folder of `src/backoffice/`, in which account. Each department's folder belongs to its head, in the
department's account. Each department's `connections/` folder, with its database credentials, belongs to the head
of IT, in the same account, so the people who use a connection never hold its password. Folders that
`owners.yaml` doesn't list, `core/`, `frontoffice/` and `analytics/`, are applied by the platform's own user.

A resource is private to its account unless its manifest shares it. A department's connection and assistant are
shared within their account; IT's PII guardrail is shared with every account, because every department's
assistant uses it.

## Adding to Stackademy

1. **Find the need.** Decide who in the company uses the new resource: the organization, a department, or the
   students. That decides its folder under `src/`, its owner and its account.
2. **Copy a neighbour.** Start from a manifest of the same kind in the same part of the company, and keep its
   header comment, tags and annotations.
3. **Give it data, if it needs any.** New tables or rows go into the generator, never into `data/` directly. New
   files go into `scripts/generate_files.py`, or into `media/` if they can't be generated.
4. **Check it.** `make check` runs the pre-commit hooks, including each kind's JSON Schema. `make test` validates
   every manifest on a Smarter platform.
5. **Tell the reader.** Add the resource to the README, where its part of the company is described.
