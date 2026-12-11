# Architecture notes

This project follows a hybrid design:

1. **Object-oriented layer:** `Application`, `Database`, `Terminal`,
   `PasswordHasher`, `ReviewSchedule`, and the repository/service/controller
   classes hold related behavior and dependencies.
2. **Functional layer:** small methods and helper functions implement focused
   operations. For example, `CardContent.parse()` validates card input and
   `ReviewSchedule.review()` calculates the next slot and due date.
3. **Separation of concerns:** controllers handle terminal interaction,
   services coordinate business rules, repositories execute SQL, and models
   represent data and scheduling rules.

Typical flow for adding a card:

`Terminal input -> CardController -> CardService -> CardRepository -> PostgreSQL`

Typical flow for reviewing a card:

`ReviewController -> ReviewService -> ReviewSchedule + CardRepository`

The design is intentionally understandable for a student presentation:
each layer has one main responsibility, and the application can be tested
without requiring every part to run through the terminal.
