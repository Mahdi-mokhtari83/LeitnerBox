# Mahdi's Digital Leitner Box

**Developer:** Mahdi Mokhtari  
**Project type:** Individual project  
**Technology:** Python, PostgreSQL, command-line interface (CLI)

## About the project

Mahdi's Digital Leitner Box is a command-line flashcard application based on the
Leitner spaced-repetition method. A user can create an account, sign in, add
question-and-answer cards, organize cards into six learning slots, edit or
delete cards, and review cards to track learning progress.

## Why this implementation uses a hybrid structure

The project combines object-oriented programming with functional,
task-oriented operations:

- **Classes and objects** represent application components such as
  `Application`, `Database`, `Terminal`, repositories, services, controllers,
  `CardContent`, and `ReviewSchedule`.
- **Small functions and methods** perform focused actions such as registering,
  adding a card, calculating a review date, and moving a card between slots.
- **Modules** separate responsibilities: authentication, database access,
  card management, review logic, security, and terminal utilities.

This hybrid approach keeps the code organized without making simple tasks
unnecessarily complicated.

## Leitner schedule

| Slot | Review interval |
|---|---:|
| 1 | Every day |
| 2 | Every 3 days |
| 3 | Every 7 days |
| 4 | Every 14 days |
| 5 | Every 30 days |
| 6 | Learned cards |

A correct answer moves a card to the next slot. An incorrect answer keeps it
in the current slot. A card that remains overdue for more than two days moves
back by one slot, except cards already marked as learned.

## Main features

- User registration and login
- Password hashing
- PostgreSQL database initialization for a new database
- Personal flashcards for each account
- Show card counts by Leitner slot
- Add, edit, and delete cards
- Random card review
- Review scheduling and overdue-card handling

## Project structure

- `main.py` — application setup and CLI navigation
- `auth.py` — registration and login flow
- `models.py` — card data model and Leitner schedule rules
- `database.py` — PostgreSQL connection and first-time initialization
- `repositories.py` — SQL operations for users and cards
- `cards.py` — card-management service and controller
- `box.py` — Leitner box display
- `review.py` — review workflow and scheduling
- `security.py` — password hashing and verification
- `utils.py` — terminal input, screen clearing, and display helpers
- `schema.sql` — database schema
- `tests/` — automated tests

## Setup

1. Install Python 3.10 or newer and PostgreSQL.
2. Create a PostgreSQL role with permission to create databases, or configure
   the application to use an existing suitable role.
3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Set the PostgreSQL environment variables:

   - `PGHOST` (default: `localhost`)
   - `PGPORT` (default: `5432`)
   - `PGUSER` (default: `leitner`)
   - `PGPASSWORD` (default: empty)
   - `PGDATABASE` (default: `leitner_box`)

5. Run the application:

   ```bash
   python main.py
   ```

On first run, the application creates the target database and its tables only
if the database does not already exist. Existing databases are left unchanged,
as required by the assignment.

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Author

**Mahdi Mokhtari**
