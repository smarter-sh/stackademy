---
name: stackademy-data
description: Use when changing Stackademy's course database, back office or files in smarter-sh/stackademy - data/stackademy.sql, data/backoffice.sql, data/backoffice-grants.txt, the PDFs in media/, the User manifests in src/core/users/, the course Catalog, owners.yaml - or scripts/generate_backoffice.py, scripts/generate_files.py or scripts/create-course-database.sh. Covers which files are generated and from what, regenerating and checking them, the database users and their grants, loading the database locally, and copying media/ to a platform's bucket.
---

# Stackademy Data

## What is generated, and from what

| File                                    | Written by                       | From                                  |
| --------------------------------------- | -------------------------------- | ------------------------------------- |
| `data/stackademy.sql`                   | hand-maintained                  | the course catalogue's single source  |
| `data/backoffice.sql`                   | `scripts/generate_backoffice.py` | its model of the company, fixed seed  |
| `data/backoffice-grants.txt`            | `scripts/generate_backoffice.py` | its `GRANTS`                          |
| `src/core/users/*.yaml`                 | `scripts/generate_backoffice.py` | the employees who may sign in         |
| `src/frontoffice/catalogs/*.yaml`       | `scripts/generate_backoffice.py` | `data/stackademy.sql`                 |
| `owners.yaml`                           | `scripts/generate_backoffice.py` | each department's head                |
| `media/syllabi/`, `media/handouts/`     | `scripts/generate_files.py`      | `data/stackademy.sql`, `data/backoffice.sql` |

Never edit a generated file by hand: change the generator, run it, and commit the generator and its output
together. The Checks workflow fails when the output is out of date.

```bash
venv/bin/python -I scripts/generate_backoffice.py          # write
venv/bin/python -I scripts/generate_backoffice.py --check  # fail if out of date
venv/bin/python -I scripts/generate_files.py               # rewrite media/
```

The seed is fixed so that every question has the same answer for as long as the data is unchanged. The README,
the tutorials and the courses quote those answers, so a change that shifts the random sequence changes them. Build
new data without drawing random numbers where you can, as `build_online` does (a test checks that it leaves the
earlier tables unchanged), and search the README and `../smarter/docs` for any figure you change.

## The database and its users

`scripts/create-course-database.sh` loads `data/stackademy.sql` then `data/backoffice.sql` into the `stackademy`
database, creates one read-only user per department from `data/backoffice-grants.txt`, and checks the result.
Every platform runs it before applying the manifests (`scripts/scripts.yaml`), with its database administrator's
credentials, so a mistake reaches every platform's database server. Each user's password is its name, which is why
the Secrets can be public; the database, not the prompt, keeps HR's salaries from other departments.

```bash
make database   # load into the smarter-mariadb container of Smarter's local environment
```

## media/

The `stackademy_course_files` FileLibraryPlugin serves `media/` from the platform's own bucket, after an operator
runs `aws s3 sync media/ s3://<the platform's bucket>/stackademy/`. That is a write to real infrastructure: hand
the command to the user, never run it.
