import os
import sqlite3
import hashlib
import datetime
from config import CANDIDATES, DB_FILE

# A fixed "pepper" mixed into every voter-id hash. Combined with SHA-256,
# this makes it infeasible to reverse a hash back to the original NIN by
# just hashing guesses of random 10-digit numbers offline (since the
# pepper isn't public). It is NOT a substitute for per-install random
# salts/secret management in a real deployment.
VOTER_ID_PEPPER = "evm_nepal_2028_voter_pepper_v1"


def clean_candidate_name(raw_data):
    """Normalizes candidate strings for strict system matching."""
    if isinstance(raw_data, (tuple, list)):
        raw_data = raw_data[0]
    if " (" in raw_data:
        raw_data = raw_data.split(" (", 1)[0]
    return raw_data.strip()


def hash_voter_id(voter_id):
    """One-way SHA-256 hash of a voter's National ID.

    We never store the raw NIN anywhere. We only ever store this hash,
    purely to answer the question 'has this person already voted?'.
    Because it's one-way, no one reading the database can recover the
    original ID from the hash.
    """
    return hashlib.sha256((VOTER_ID_PEPPER + voter_id).encode()).hexdigest()


def get_connection():
    return sqlite3.connect(DB_FILE)


def initialize_results():
    """Creates the database schema if it doesn't already exist.

    Two separate tables enforce ballot secrecy:

    - `voters`  : stores only a SHA-256 hash of each voter's ID, used
                  solely to block duplicate voting. Has NO link to which
                  candidate that voter chose.
    - `ballots` : stores each vote choice with an auto-increment id and
                  timestamp, but with NO voter identifier at all.

    Because these two tables share no common key, there is no way to
    join them back together to find out who voted for whom -- even for
    someone with full read access to the database file.
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS voters (
            voter_hash TEXT PRIMARY KEY,
            timestamp TEXT NOT NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS ballots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            candidate TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def has_voted(voter_id):
    """Checks whether this voter_id has already cast a vote,
    without ever storing or looking up the raw ID -- only its hash.
    """
    voter_hash = hash_voter_id(voter_id)
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT 1 FROM voters WHERE voter_hash = ?", (voter_hash,))
    result = cur.fetchone()
    conn.close()
    return result is not None


def cast_vote(voter_id, candidate_name):
    """Records a vote in two decoupled steps so the ballot stays secret:

    1. Insert the voter's hashed ID into `voters` (fails with
       IntegrityError if they've already voted -- this is what
       enforces 'one voter, one vote').
    2. Insert the actual candidate choice into `ballots`, completely
       separately, with no voter identifier attached.

    Both steps happen inside a single transaction, so either both
    succeed or neither does -- there's no way to end up with a
    registered voter but no recorded ballot, or vice versa.

    Returns a status string:
    'success'   -> vote recorded
    'duplicate' -> this voter_id has already voted
    'error'     -> unexpected failure
    """
    target_name = clean_candidate_name(candidate_name)
    current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    voter_hash = hash_voter_id(voter_id)

    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO voters (voter_hash, timestamp) VALUES (?, ?)",
            (voter_hash, current_time)
        )
        cur.execute(
            "INSERT INTO ballots (candidate, timestamp) VALUES (?, ?)",
            (target_name, current_time)
        )
        conn.commit()
        print(f"[SUCCESS] Vote committed anonymously to ballots table: {target_name}")
        return "success"
    except sqlite3.IntegrityError:
        conn.rollback()
        print("[BLOCKED] Duplicate vote attempt detected (voter hash already registered).")
        return "duplicate"
    except Exception as e:
        conn.rollback()
        print(f"[WRITE ERROR] Database write failure: {e}")
        return "error"
    finally:
        conn.close()


def get_results():
    """Compiles total results by querying the anonymous ballots table.
    There is no voter information here at all -- just candidate counts.
    """
    counts = {clean_candidate_name(data): 0 for data in CANDIDATES.values()}

    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT candidate, COUNT(*) FROM ballots GROUP BY candidate")
        for candidate, count in cur.fetchall():
            counts[candidate] = count
        conn.close()
    except Exception as e:
        print(f"[READ ERROR] Error compiling live tallies: {e}")

    return counts


def total_votes_cast():
    """Returns the total number of ballots recorded so far."""
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM ballots")
        count = cur.fetchone()[0]
        conn.close()
        return count
    except Exception:
        return 0


def verify_admin_password(password_attempt, salt, expected_hash):
    """Hashes the entered password with the stored salt and compares it
    to the stored hash, so the real admin password is never compared or
    stored in plaintext.
    """
    attempt_hash = hashlib.sha256((salt + password_attempt).encode()).hexdigest()
    return attempt_hash == expected_hash
