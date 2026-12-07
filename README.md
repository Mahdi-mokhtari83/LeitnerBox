# Digital Leitner Box

A command-line flashcard application built with Python, PostgreSQL and object-oriented programming. It supports user registration, login, flashcard management and spaced-repetition reviews using the Leitner method.

## Features

- PostgreSQL database and table creation on the first run
- User registration and login
- Secure password hashing with PBKDF2-HMAC-SHA256
- Six Leitner slots
- Add, edit and delete flashcards
- Random flashcard review
- Automatic promotion after a successful review
- Automatic demotion when a review is more than two days overdue
- Separate modules for authentication, database access, models and application services

## Leitner intervals

| Slot | Review interval |
|---|---:|
| 1 | 1 day |
| 2 | 3 days |
| 3 | 7 days |
| 4 | 14 days |
| 5 | 30 days |
| 6 | Learned; no scheduled review |

A correct answer moves a card to the next slot. An incorrect answer leaves it in the current slot. A card that is more than two days overdue moves back one slot. Slot 1 is the lowest slot, so an overdue card there remains in slot 1.

## Requirements

- Python 3.10 or newer
- PostgreSQL 13 or newer
- A PostgreSQL role with permission to create the project database on first run

## Installation

1. Create and activate a virtual environment:

   **Windows PowerShell**
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   **Linux / macOS**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Configure PostgreSQL environment variables. Example for Windows PowerShell:

   ```powershell
   $env:PGHOST = "localhost"
   $env:PGPORT = "5432"
   $env:PGUSER = "postgres"
   $env:PGPASSWORD = "your_postgres_password"
   $env:PGDATABASE = "leitner_box"
   ```

   On Linux / macOS, use `export` for the same variables.

4. Start the application:

   ```bash
   python main.py
   ```

The application creates the database and its tables only when the target database does not already exist. In accordance with the assignment requirement, an existing database is not altered or migrated automatically.

## Adding a flashcard

Enter the question and answer in this format:

```text
Question :: Answer
```

## Project structure

```text
LeitnerBox/
├── auth.py
├── box.py
├── cards.py
├── config.py
├── database.py
├── main.py
├── models.py
├── repositories.py
├── review.py
├── schema.sql
├── security.py
├── utils.py
├── tests/
│   └── test_core.py
├── requirements.txt
├── run.ps1
├── .gitignore
└── README.md
```

## Notes

- Passwords are never stored as plain text.
- Each user's cards are queried and modified using that user's ID.
- Do not commit database passwords or other secrets to Git.


## Running tests

The project includes unit tests for flashcard parsing, Leitner review scheduling and password hashing. Run them from the project root with:

```bash
python -m unittest discover -s tests -v
```
