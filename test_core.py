import unittest
from datetime import date, timedelta

from models import CardContent, ReviewSchedule
from security import PasswordHasher


class CardContentTests(unittest.TestCase):
    def test_parse_question_and_answer(self):
        card = CardContent.parse("  What is Python? :: A programming language  ")
        self.assertEqual(card.question, "What is Python?")
        self.assertEqual(card.answer, "A programming language")

    def test_reject_missing_separator(self):
        with self.assertRaises(ValueError):
            CardContent.parse("Question without answer")

    def test_reject_empty_answer(self):
        with self.assertRaises(ValueError):
            CardContent.parse("Question ::   ")


class ReviewScheduleTests(unittest.TestCase):
    def setUp(self):
        self.schedule = ReviewSchedule(clock=lambda: date(2026, 12, 6))

    def test_slot_intervals(self):
        expected_days = {1: 1, 2: 3, 3: 7, 4: 14, 5: 30}
        for slot, days in expected_days.items():
            with self.subTest(slot=slot):
                self.assertEqual(self.schedule.due(slot), date(2026, 12, 6) + timedelta(days=days))

    def test_correct_answer_moves_forward(self):
        self.assertEqual(self.schedule.review(2, True), (3, date(2026, 12, 13)))

    def test_incorrect_answer_stays_in_slot(self):
        self.assertEqual(self.schedule.review(2, False), (2, date(2026, 12, 9)))

    def test_slot_five_correct_answer_is_learned(self):
        self.assertEqual(self.schedule.review(5, True), (6, None))

    def test_overdue_card_moves_back_one_slot(self):
        self.assertEqual(self.schedule.demote(4), (3, date(2026, 12, 13)))

    def test_learned_slot_has_no_due_date(self):
        self.assertIsNone(self.schedule.due(6))


class PasswordHasherTests(unittest.TestCase):
    def test_password_hash_verifies(self):
        hasher = PasswordHasher(iterations=1000)
        encoded = hasher.hash_password("correct horse battery staple")
        self.assertNotEqual(encoded, "correct horse battery staple")
        self.assertTrue(hasher.verify_password("correct horse battery staple", encoded))
        self.assertFalse(hasher.verify_password("wrong password", encoded))


if __name__ == "__main__":
    unittest.main()
