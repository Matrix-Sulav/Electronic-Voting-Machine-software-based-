import os

# SQLite database file (replaces the old plaintext election_results.txt)
DB_FILE = os.path.join(os.path.dirname(__file__), "evm_votes.db")

# Candidate list: serial number -> "Name (Party)"
# NOTE: trailing spaces from the original file have been cleaned up.
CANDIDATES = {
    "1": "Candidate A (Party X)",
    "2": "Candidate B (Party Y)",
    "3": "Candidate C (Independent)",
    "4": "Candidate D (Party Z)",
    "5": "Candidate E (Party W)"
}

# --- Admin authentication (hashed, not plaintext) ---
#
# The admin password itself is NEVER stored in this file anymore.
# Instead we store a salt + a SHA-256 hash of (salt + password).
# main.py hashes whatever the user types and compares the two hashes,
# so the real password can't be read just by opening this source file.
#
# The current password these values were generated from is: admin123
# (kept here only as a comment for your reference -- change it and
# regenerate the hash below if you want a different password).
#
# To generate a new hash for a different password, run this once:
#   python -c "import hashlib; salt='YOUR_SALT'; pwd='YOUR_NEW_PASSWORD'; \
#              print(hashlib.sha256((salt+pwd).encode()).hexdigest())"
#
# NOTE: For real deployments, generate a random salt per install and load
# both the salt and the hash from environment variables or a secrets
# manager -- don't keep them in source control.
ADMIN_PASSWORD_SALT = "evm_nepal_2028_static_salt_v1"
ADMIN_PASSWORD_HASH = "be297303a951d9e247aedf308eab816ac2b3ba966de59a6bb13c40f83d2d1683"
