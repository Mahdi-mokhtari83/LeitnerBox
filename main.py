import sys

import psycopg

from auth import AuthController, AuthService
from box import BoxController, BoxService
from cards import CardController, CardService
from database import Database
from models import ReviewSchedule
from repositories import CardRepository, UserRepository
from review import ReviewController, ReviewService
from security import PasswordHasher
from utils import Terminal


class Application:
    def __init__(self, database=None, terminal=None, schedule=None, hasher=None):
        self.database = database or Database()
        self.terminal = terminal or Terminal()
        self.schedule = schedule or ReviewSchedule()
        self.hasher = hasher or PasswordHasher()

        self.users = UserRepository(self.database)
        self.cards = CardRepository(self.database)

        self.auth_service = AuthService(self.users, self.hasher)
        self.box_service = BoxService(self.cards, self.schedule)
        self.card_service = CardService(self.cards)
        self.review_service = ReviewService(self.cards, self.schedule)

        self.auth = AuthController(self.auth_service, self.terminal)
        self.box = BoxController(self.box_service, self.terminal)
        self.card_manager = CardController(self.card_service, self.terminal)
        self.review = ReviewController(self.review_service, self.terminal)

    def dashboard(self, user):
        actions = {
            "1": self.box.show_box,
            "2": self.box.add_card,
            "3": self.card_manager.modify_card,
            "4": self.review.review_cards,
        }

        while True:
            adjusted = self.review_service.apply_overdue(user["id"])
            if adjusted:
                print(f"Overdue policy applied to {adjusted} card(s).")

            print(
                "\n" + "=" * 44 + "\n"
                "       MAHDI'S DIGITAL LEITNER BOX\n"
                + "=" * 44 + "\n"
                f"  Signed in as: {user['username']}\n"
                "  1) Show my box\n"
                "  2) Add a flashcard\n"
                "  3) Edit / delete a card\n"
                "  4) Review my cards\n"
                "  5) Logout\n"
                + "-" * 44
            )
            choice = self.terminal.ask("Choice: ").strip()

            if choice == "5":
                print("Logged out successfully.")
                return

            try:
                action = actions.get(choice)
                if action is None:
                    self.terminal.pause("Invalid choice. Please try again.")
                else:
                    action(user["id"])
            except ValueError as exc:
                self.terminal.pause(str(exc))

    def run(self):
        try:
            created = self.database.initialize()
            if created:
                print("Database and tables created successfully.")

            while True:
                print(
                    "\n" + "=" * 44 + "\n"
                    "       MAHDI'S DIGITAL LEITNER BOX\n"
                    "       Personal learning, one card at a time\n"
                    + "=" * 44 + "\n"
                    "  1) Create account\n"
                    "  2) Login\n"
                    "  3) Exit\n"
                    + "-" * 44
                )
                choice = self.terminal.ask("Choice: ").strip()

                try:
                    if choice == "1":
                        self.auth.register_user()
                    elif choice == "2":
                        user = self.auth.login_user()
                        if user:
                            self.dashboard(user)
                    elif choice == "3":
                        print("Goodbye!")
                        return
                    else:
                        self.terminal.pause("Invalid choice. Please try again.")
                except ValueError as exc:
                    self.terminal.pause(str(exc))

        except (EOFError, KeyboardInterrupt):
            print("\nProgram stopped.")
        except psycopg.Error:
            print(
                "Database connection failed. Check PostgreSQL and your "
                "PGHOST, PGPORT, PGUSER, PGPASSWORD and PGDATABASE settings.",
                file=sys.stderr,
            )
            raise SystemExit(1)


def main():
    Application().run()


if __name__ == "__main__":
    main()
