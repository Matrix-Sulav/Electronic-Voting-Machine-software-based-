# Nepal Electronic Voting Machine (EVM) – Software Prototype

A desktop-based Electronic Voting Machine (EVM) prototype developed using Python and Tkinter as an academic group project at Kathmandu University.

The application demonstrates voter identification, duplicate-vote prevention, database-based vote storage, basic authentication, and an administrative dashboard with live vote statistics.

> **Disclaimer:** This is an educational software prototype, not a certified or production-ready election system.

## 1. Project Overview

The Nepal Electronic Voting Machine (EVM) is a software-based voting application designed to demonstrate the fundamental workflow of an electronic voting system.

The application allows a voter to enter a mock 10-digit National Identification Number (NIN), verify their eligibility within the prototype, cast a vote for a candidate, and prevent the same identifier from voting more than once.

An administrative dashboard provides access to candidate-wise vote counts and graphical representations of the election results.

The system uses SQLite for local data storage and SHA-256 hashing to avoid storing voter identification numbers directly.

## 2. Project Objectives

- Develop a desktop-based electronic voting application.
- Implement voter identification and validation.
- Prevent duplicate voting through database constraints.
- Store voter verification records and ballots separately.
- Implement basic administrator authentication.
- Display election results through an administrative dashboard.
- Demonstrate fundamental database management and data-integrity concepts.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Tkinter | Graphical User Interface (GUI) |
| SQLite | Local database management |
| SHA-256 | Hashing voter identifiers and administrator credentials |
| Tkinter Canvas | Graphical vote-count visualization |

The application primarily uses Python's standard library and does not require external Python packages.

## 4. Key Features

### Voter Identification
- Accepts a mock 10-digit National Identification Number.
- Validates the input format.
- Uses SHA-256 hashing with a pepper before storing voter verification records.
- Checks whether an identifier has already been used.

### Duplicate-Vote Prevention
- Uses a database uniqueness constraint to prevent duplicate voter registrations.
- Performs an additional duplicate-vote check during vote submission.
- Uses database transactions to maintain consistency when recording voter verification and ballot information.

### Voting Interface
- Provides a graphical ballot interface.
- Displays available candidates.
- Allows voters to select a candidate and confirm their choice.

### Administrative Dashboard
- Provides administrator authentication.
- Displays candidate-wise vote totals.
- Shows the total number of votes recorded.

### Live Vote Visualization
- Includes a graphical bar chart using Tkinter Canvas.
- Refreshes vote counts automatically while the chart window remains open.

## 5. System Architecture

The application is organized into three main Python modules.

| Module | Responsibility |
|---|---|
| `main.py` | Main application, GUI, screen navigation, voting interface and administrative dashboard |
| `config.py` | Candidate configuration, database path and administrator authentication settings |
| `database.py` | SQLite database operations, voter hashing and duplicate-vote validation |

The `images/` directory contains candidate images used by the graphical interface.

## 6. Voting Workflow

1. The voter enters a mock 10-digit National Identification Number.
2. The application validates the input format.
3. The identifier is hashed using SHA-256 with a pepper.
4. The database is checked to determine whether the identifier has already voted.
5. If the identifier is eligible within the prototype, the ballot interface is displayed.
6. The voter selects a candidate and confirms the vote.
7. The application records the voter verification hash and ballot in separate database tables within a transaction.
8. The administrative dashboard displays updated vote totals.

## 7. Database Design

The application uses SQLite with two primary tables.

### Voters Table

| Field | Description |
|---|---|
| `voter_hash` | SHA-256 hash of the voter identifier; primary key |
| `timestamp` | Time of voter registration |

### Ballots Table

| Field | Description |
|---|---|
| `id` | Unique ballot record identifier |
| `candidate` | Selected candidate |
| `timestamp` | Time the ballot was recorded |

The tables do not share a direct voter-to-ballot identifier. This design aims to reduce direct linkage between voter verification records and individual ballot selections.

Database transactions help ensure that both records are committed together or rolled back if an error occurs.

## 8. Security Implementation

The prototype demonstrates several basic security concepts:

- **SHA-256 hashing:** Voter identifiers are hashed before being stored in the database.
- **Pepper:** A fixed pepper value is combined with voter identifiers before hashing.
- **Administrator authentication:** The administrator password is checked using a salted SHA-256 hash rather than being compared directly as plaintext.
- **Duplicate-vote prevention:** Database constraints and application-level validation help prevent repeated voting.
- **Transactional database operations:** Related database writes are performed within a transaction.

### Security Limitations

Despite these measures, the application is not suitable for real-world elections.

- The voter identification process does not connect to an official civil or electoral registry.
- The 10-digit identifier is checked for format, not genuine identity.
- SHA-256 hashing with a publicly available pepper does not prevent offline guessing of low-entropy identifiers.
- The database is not encrypted at rest.
- The salt and pepper values are fixed in the source code.
- Administrator authentication lacks production-grade password hashing and rate limiting.
- Separate database tables do not guarantee complete ballot anonymity; timing and other side-channel information could potentially create correlations.
- The system has not undergone independent security auditing or certification.

The administrator credential included in this academic prototype is for demonstration purposes only. It must never be reused in a real application.

## 9. Requirements

- Python 3.9 or later
- Tkinter
- SQLite

Tkinter and SQLite are included with standard Python installations in most environments.

On Ubuntu or other Debian-based Linux distributions, Tkinter may need to be installed separately:

```bash
sudo apt-get install python3-tk
```

No external Python packages are required for the core application.

## 10. Installation and Execution

### Step 1: Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/EVM-Voting-System.git
```

### Step 2: Open the project directory

```bash
cd EVM-Voting-System
```

### Step 3: Run the application

```bash
python main.py
```

The application should launch its graphical interface.

The SQLite database is created automatically when the application initializes, if it does not already exist.

## 11. Testing

The prototype was tested against scenarios including:

- Valid 10-digit mock voter identifiers.
- Invalid identifier formats.
- Duplicate voting attempts.
- Vote submission and database storage.
- Administrator dashboard access.
- Candidate-wise vote tally display.

The project report documents the testing process and the corrections made during development.

## 12. Future Improvements

Potential improvements include:

- Integration with an authorized voter-verification system.
- Stronger password hashing algorithms such as Argon2, bcrypt or PBKDF2.
- Secure management of application secrets.
- Database encryption and tamper monitoring.
- Administrator access controls and login rate limiting.
- Independent security testing and auditing.
- Voter-verifiable audit mechanisms.
- Hardware integration for a physical voting-machine prototype.

## 13. Project Information

**Project Type:** Academic Group Project  
**Institution:** Kathmandu University, School of Science  
**Course:** DSMA 299  
**Academic Year:** 2026  
**Project Category:** Desktop Application / Database Management / Information Security

### Team Members

- Sulav Satyal
- Deepak Upadhayay
- Abishek Budathoki
- Ishan Poudel

## 14. Disclaimer

This project was developed for academic learning and demonstration purposes. It illustrates basic concepts of electronic voting, GUI development, database management, hashing and data integrity.

It is not intended for deployment in official elections or any environment requiring certified election security, verified voter identity
or legally binding voting results.

## Application Screenshots

![EVM Application Overview](screenshots/output.png)
