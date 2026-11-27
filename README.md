# REST API Data Fetcher and Processor

A Python pipeline that fetches structured JSON from a public REST API,
parses and filters the records, and bulk-ingests them into normalised
database tables.

Built with **Python, Requests, JSON and MySQL**.

## What it does

1. **Fetch** — `src/fetcher.py` GETs `/users` and `/posts` from the API
   (default: JSONPlaceholder) with timeouts, retries with backoff on
   server errors, and clear exceptions on client errors.
2. **Parse & filter** — `src/parser.py` flattens nested JSON (address,
   company) into schema-shaped rows and drops incomplete records and
   posts whose author does not exist.
3. **Store** — `src/storage.py` bulk-inserts the batch with a single
   `executemany` call per table into a normalised schema: `users` is the
   parent table, `posts` references it by foreign key, so each author is
   stored once. Re-running is safe (upserts on primary key).

## Project structure

```
main.py            entry point / CLI
schema.sql         normalised MySQL schema
src/
  config.py        environment-based configuration
  fetcher.py       HTTP layer (retries, error handling)
  parser.py        validation, flattening, filtering
  storage.py       MySQL storage + SQLite fallback
tests/
  test_fetcher.py  fetcher behaviour with a fake HTTP session
  test_parser.py   parsing and filtering rules
```

## Run it

```bash
pip install -r requirements.txt

# Zero-setup demo (SQLite file database):
python main.py

# Against MySQL:
cp .env.example .env   # fill in your MySQL credentials
python main.py --db mysql
```

Example output:

```
Fetching users and posts from https://jsonplaceholder.typicode.com ...
Parsed 10 valid users and 100 valid posts (from 10 / 100 raw records).
Stored 10 users and 100 posts.
```

## Tests

```bash
pip install pytest
pytest
```

## Example queries

`queries.sql` has the kind of questions this data can answer once it is
in MySQL — posts per user (JOIN + GROUP BY), above-average authors
(subquery + HAVING), keyword search over titles, and posts per company.

## Design decisions

- **Normalise, don't dump.** Storing the raw JSON in one table would be
  easier, but then every post repeats its author's details. Two tables
  with a foreign key keep the data clean and queryable.
- **Bulk insert with upserts.** One `executemany` per table instead of a
  loop of single inserts, and `ON DUPLICATE KEY UPDATE` so re-running
  the pipeline refreshes data instead of crashing on duplicate keys.
- **Fail fast on 4xx, retry on 5xx.** A 404 will never succeed by
  retrying; a 503 often will. The fetcher treats them differently.
- **SQLite fallback.** Same storage interface, zero setup — useful for
  trying the project without installing MySQL first.

## What I learned

- How much of "working with APIs" is actually error handling — timeouts,
  status codes and bad records — not the happy-path request.
- Why schema design matters: the queries in `queries.sql` are only
  simple because the tables were normalised first.
- Writing the parser tests first made the filtering rules explicit
  (which records count as valid, and why).

## Future improvements

- Pagination support for APIs that return results in pages
- A `--source` flag to switch between different public APIs
- Scheduled runs with logging instead of manual execution

## Tech

Python · Requests · JSON · MySQL (mysql-connector-python) · SQLite · pytest
