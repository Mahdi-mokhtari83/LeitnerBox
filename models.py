from dataclasses import dataclass
from datetime import date, timedelta
from config import INTERVALS

@dataclass(frozen=True)
class CardContent:
    question: str
    answer: str

    def __post_init__(self):
        if not isinstance(self.question, str) or not isinstance(self.answer, str):
            raise ValueError('Question and answer must be text.')
        if not self.question.strip() or not self.answer.strip():
            raise ValueError('Question and answer cannot be empty.')
        object.__setattr__(self, 'question', self.question.strip())
        object.__setattr__(self, 'answer', self.answer.strip())

    @classmethod
    def parse(cls, text):
        if '::' not in text:
            raise ValueError('I need Question :: Answer.')
        question, answer = (part.strip() for part in text.split('::', 1))
        if not question or not answer:
            raise ValueError('Question and answer cannot be empty.')
        return cls(question, answer)

class ReviewSchedule:

    def __init__(self, clock=None, intervals=None):
        self.clock = clock or date.today
        self.intervals = dict(INTERVALS if intervals is None else intervals)

    def today(self, value=None):
        return self.clock() if value is None else value

    @staticmethod
    def validate_slot(slot):
        if type(slot) is not int or slot not in range(1, 7):
            raise ValueError('Slot must be between 1 and 6.')

    def due(self, slot, today=None):
        self.validate_slot(slot)
        return None if slot == 6 else self.today(today) + timedelta(days=self.intervals[slot])

    def review(self, slot, learned, today=None):
        self.validate_slot(slot)
        if type(learned) is not bool:
            raise ValueError('The review result must be yes or no.')
        if slot == 6:
            raise ValueError('This card is already learned.')
        next_slot = slot + 1 if learned else slot
        return (next_slot, self.due(next_slot, today))

    def demote(self, slot, today=None):
        self.validate_slot(slot)
        if slot == 6:
            raise ValueError('Learned cards do not expire.')
        previous = max(1, slot - 1)
        return (previous, self.due(previous, today))

    def overdue_cutoff(self, today=None):
        return self.today(today) - timedelta(days=2)
