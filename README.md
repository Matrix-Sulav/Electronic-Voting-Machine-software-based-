# EVM Nepal 2028 — Mock Voting Machine (Fixed Version)

A desktop GUI prototype of an Electronic Voting Machine, built with Python's
Tkinter. This is a **demo/prototype**, not a certified real-world voting
system.

## What was fixed vs. the original version

1. **Duplicate voting was possible** — the original just appended lines to a
   text file with no check. Now votes are stored in a **SQLite database**
   (`evm_votes.db`) with `voter_id` as a `UNIQUE`/`PRIMARY KEY` column, so a
   second vote attempt from the same National ID (NIN) is rejected both:
   - at the **verification screen** (blocks re-entry immediately), and
   - as a safety-net inside `cast_vote()` itself.
2. **Plaintext file storage** replaced with a real (if simple) database,
   making results queryable and safe from partial/corrupted writes.
3. **Connection-leak bug** — while building the fix, a bug was found where a
   duplicate-vote attempt left the database connection open, which then
   locked the file for the *next* voter. Fixed with a `try/finally` so the
   connection always closes.
4. **Cleaned up candidate data** — removed stray trailing spaces in names.
5. Admin panel now shows **live totals** pulled straight from the database.
6. **Live bar chart dashboard added** — the admin panel's existing text list
   is unchanged, but there's now a "📊 View Charts" button next to it that
   opens a second window with a bar chart (drawn on a Tkinter `Canvas`, no
   extra libraries needed). This chart window auto-refreshes every second
   for as long as it stays open, so vote counts update live as votes come
   in.
7. **Data security added (hashing, ballot secrecy)** — see the dedicated
   section below.

## Data security: what's hashed and how

Earlier versions of this project stored voter IDs and vote choices
together in plaintext, in the same row. That meant anyone who opened the
database file could see exactly who voted for whom, which defeats the
whole point of a secret ballot. This version fixes that:

- **Voter IDs are never stored.** Only a one-way `SHA-256` hash of each ID
  (mixed with a fixed "pepper" string) is stored, in a `voters` table, and
  it's used **only** to check "has this ID already voted?" — you cannot
  reverse a SHA-256 hash back into the original 10-digit ID.
- **Votes are stored completely separately**, in a `ballots` table that
  has no voter identifier column at all — just the candidate and a
  timestamp. Because the two tables share no common key, there is no
  query that can join them back together to reveal who voted for whom.
- Casting a vote writes to both tables **in a single transaction**: if
  anything fails, both inserts roll back together, so you can never end
  up with a "registered voter" and no matching ballot, or a ballot with
  no registered voter.
- **The admin password is no longer stored in the source code.** Instead,
  `config.py` stores a salt and a `SHA-256` hash of `(salt + password)`.
  When you enter the password, it gets hashed the same way and only the
  hashes are compared — the real password (`admin123`, unless you change
  it) never appears in plaintext in the code.

### What this does *not* protect against (still a prototype)

- The `evm_votes.db` file itself is **not encrypted at rest** — someone
  with direct file access can still open it and see aggregate vote counts
  per candidate (just not who cast them). Encrypting the whole file would
  need an extra package like `sqlcipher3` (`pip install sqlcipher3`).
- The pepper/salt values are fixed strings in the source code, which is
  fine for a demo but not for a real deployment — in production these
  should be randomly generated per install and kept in a secrets manager,
  not committed to source control.
- There's no protection against someone with access to the machine
  reading data mid-process (e.g. memory inspection) — this only protects
  data at rest in the database file and in source code.

## Project structure
```
evm_nepal/
├── main.py              # GUI application (run this)
├── config.py            # Candidates list + admin password
├── database.py          # SQLite storage logic
├── images/               # Candidate photos (1.png ... 5.png)
└── evm_votes.db          # Created automatically on first run
```

## Requirements

- Python 3.9+ (3.12 recommended)
- Tkinter (comes bundled with Python on Windows/macOS installers)
  - On Linux, if you get `ModuleNotFoundError: No module named 'tkinter'`,
    install it separately:
    ```bash
    sudo apt-get install python3-tk
    ```
- No external pip packages needed — everything used (`tkinter`, `sqlite3`,
  `datetime`, `os`) is part of the Python standard library.

## How to run (VS Code)

1. Unzip this project and open the `evm_nepal` folder in VS Code
   (`File > Open Folder...`).
2. Make sure the Python extension is installed and a Python 3.9+ interpreter
   is selected (bottom-right corner of VS Code, or `Ctrl+Shift+P` →
   `Python: Select Interpreter`).
3. Open `main.py`.
4. Run it either by:
   - Clicking the ▶ "Run Python File" button top-right, or
   - Opening a terminal (`` Ctrl+` ``) and running:
     ```bash
     python main.py
     ```
5. A window titled **"Nepal Electronic Voting Machine (EVM) 2028"** should
   open.

## How to use it

1. **Verification screen** — enter any 10-digit number as a mock National
   ID (e.g. `1234567890`) and click "Verify Identification".
2. **Ballot screen** — click "VOTE 🗳️" next to a candidate, then confirm.
3. Try verifying with the **same ID again** — you'll now correctly get
   "Already Voted", instead of being allowed to vote again.
4. **Admin Panel** — click "Admin Panel" in the footer, enter the password
   `admin123`, and you'll see live vote tallies per candidate and the total
   votes cast.
5. **View Charts** — inside the admin panel, click "📊 View Charts" to open
   a live bar-chart window. Leave it open, cast a few more votes in another
   session, and watch the bars update automatically (refreshes every
   second) — no need to reopen the window.

## Known limitations (still a prototype, not production-grade)

- Admin password is now hashed (see "Data security" above), but the
  salt/hash pair still lives in `config.py` in source control — for real
  use, load these from an environment variable or secrets manager instead.
- National ID is only checked for format (10 digits), not verified against
  a real electoral roll.
- No encryption of the database file itself at rest, and no network
  transport involved (this app has no network component — it's fully
  local/offline).
- Not audited for real election security standards (no cryptographic
  ballot receipts, no tamper-evidence, no threshold cryptography, etc.).
  Treat this strictly as a learning/demo project.

## Resetting the vote data

To start fresh, simply delete `evm_votes.db` from the `evm_nepal` folder and
run the app again — it will be recreated automatically.
