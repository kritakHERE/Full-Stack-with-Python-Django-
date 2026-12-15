# Day 3 learning log

Dec 14, 2026 · @Kritak Aryal

## Postgres (10 min block)

I created a user, granted it access to the `college` database, and built and filled my first table, `python`. Roles, databases, grants, login and basic row commands all worked.

**Setup commands**

```sql
psql -U postgres
CREATE USER myuser WITH PASSWORD 'password';
GRANT ALL PRIVILEGES ON DATABASE college TO myuser;
\c college
GRANT ALL ON SCHEMA public TO myuser;   -- run as postgres, inside college
```

**Connecting and switching**

```
psql -U myuser -d college -h localhost
\c college            -- switch database
\c college myuser     -- switch database and user
\conninfo             -- who and where am I
```

**psql shortcuts**

| Command | What it does |
| --- | --- |
| `\l` | list databases |
| `\du` | list users |
| `\dt` | list tables |
| `\d python` | describe a table |
| `\x` | toggle vertical display |
| `\pset pager off` | turn off the `(more)` pager for this session |
| `\q` | quit |

**Mistakes I hit and what fixed them**

| Mistake | Cause | Fix |
| --- | --- | --- |
| `create user 'user'@'localhost' identified by ...` failed | MySQL syntax | `CREATE USER name WITH PASSWORD '...';` |
| Prompt stuck on `postgres-#` | missing `;` | end every statement with `;` |
| `grant all privilege` failed | typo | `PRIVILEGES` |
| `permission denied for schema public` | Postgres 15+ does not let normal users create tables in `public` | run `GRANT ALL ON SCHEMA public TO myuser;` as postgres, connected to `college` |
| `no privileges were granted` warning | I ran the grant as `myuser`, who does not own the schema | run it as postgres |
| Grant had no effect | I connected with `psql -U postgres` (no `-d`), so it hit the wrong database | use `psql -U postgres -d college` |
| `column "CPython" does not exist` | double quotes mean names | single quotes for values: `'CPython'` |

**Other facts learned**

- `(4 rows)` under a result is the row count. If it is there, nothing was cut off.
- `\l` shows `(more)` only when the output is taller than the window. `space` for the next page, `q` to quit.
- `trust` in `pg_hba.conf` skips the password check. It does not change permissions. Fine on my own laptop, switch back to `scram-sha-256` later.
- A `GRANT` in one terminal shows nothing in another. Retry the failed command to see it.

**The logic of selecting and changing things**

The hierarchy is server, database, table, row, column. Every command is `VERB + WHAT + WHICH ONE`.

| Level | Create | Look at | Change | Delete |
| --- | --- | --- | --- | --- |
| Database | `CREATE DATABASE` | `\l` | `ALTER DATABASE` | `DROP DATABASE` |
| Table | `CREATE TABLE` | `\dt`, `\d` | `ALTER TABLE` | `DROP TABLE` |
| Row | `INSERT INTO` | `SELECT ... FROM` | `UPDATE ... SET` | `DELETE FROM` |

- A database is chosen by connecting to it, not inside the query. A table is named in the query. Rows are chosen with `WHERE`.
- `UPDATE` or `DELETE` without `WHERE` hits every row.
- Safe habit: run the `SELECT ... WHERE` first, check the rows, then swap in `DELETE`.
- `DELETE` removes chosen rows, `TRUNCATE` removes all rows, `DROP TABLE` removes the table itself.
- `BEGIN; ... ROLLBACK;` undoes changes, `COMMIT;` keeps them.

**My first table**

```sql
CREATE TABLE python (
  id SERIAL PRIMARY KEY,
  name VARCHAR(20) NOT NULL,
  version VARCHAR(15),
  created_at TIMESTAMP DEFAULT NOW()
);
INSERT INTO python (name, version) VALUES ('CPython', '3.12');
SELECT * FROM python;
```

## Python: what I discovered explicitly

Four things stood out in class, each one tied to something I had already seen without understanding it.

**1. Indentation replaces curly braces for code blocks**

Python marks a block by indentation. The convention is 4 spaces (PEP 8), and a block must be consistent. Mixing tabs and spaces in one block gives an `IndentationError`, so let the editor insert 4 spaces on Tab.

**2. Multiple assignment (unpacking)**

```python
a, b = 1, 2
a, b = b, a          # swap, no temp variable
x = y = 0            # same value to both
X_train, X_test, y_train, y_test = train_test_split(X, y)
```

This explains the four variables on the left of `train_test_split`. The function returns 4 things and unpacking hands one to each name. The number of names must match the number of values, or Python raises a `ValueError`.

**3. Type conversion and `bool()`**

`bool()` takes almost anything. Empty or zero is `False`, everything else is `True`.

```python
bool("")      # False
bool(0)       # False
bool([])      # False
bool(None)    # False
bool("h")     # True
bool("False") # True   <- non-empty string, gotcha
bool("0")     # True   <- same gotcha
```

Conversions such as `int("abc")` or `int("3.5")` raise a `ValueError`. That is what `try/except` is for.

**4. Curly braces are for data (dict and set), not code blocks**

```python
{"a": 1}    # dict (key: value)
{1, 2, 3}   # set (values only)
{}          # empty DICT, not an empty set
set()       # empty set
f"{name}"   # third use: placeholder inside an f-string
```

## Handling the "I have already done this" boredom

Boredom on review material means the input is too easy, so I change what I do with it instead of switching tasks.

- Type the example from memory before the instructor shows it. Right means I know it, wrong means that is today's lesson.
- Test out with a 5-minute exercise, then skip what I can already do.
- Raise the difficulty one notch: ask what happens with bad input, or how it connects to a database.
- Keep a parking-lot line for stray ideas and review it at the end of the session, not during.
- Rule: bored means speed up or test out, never switch tasks.

## Next steps and self-test

- [ ] Make `\pset pager off` permanent: create `%APPDATA%\postgresql\psqlrc.conf` with that one line
- [ ] Turn password login back on later: set a password for `postgres`, change `trust` to `scram-sha-256` in `pg_hba.conf`, then `SELECT pg_reload_conf();`
- [ ] Practice on the `python` table: `LIKE`, `ORDER BY`, `UPDATE ... WHERE`, `DELETE ... WHERE`, `COUNT(*)`
- [ ] Python four-part test from a blank file: a dict of students, a loop that prints them, a function that returns a grade from marks, and `try/except` for bad input
- [ ] Answer without running it: what does `type({})` print, and what does `bool({})` give?
