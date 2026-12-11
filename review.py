from database import Database
from models import ReviewSchedule
from repositories import CardRepository
from utils import Terminal

class ReviewService:

    def __init__(self, cards, schedule):
        self.cards = cards
        self.schedule = schedule

    def counts(self, user_id, today=None):
        return self.cards.counts(user_id, self.schedule.today(today))

    def apply_overdue(self, user_id, today=None):
        today = self.schedule.today(today)
        with self.cards.transaction() as conn:
            rows = self.cards.lock_overdue(conn, user_id, self.schedule.overdue_cutoff(today))
            for card in rows:
                slot, due = self.schedule.demote(card['slot'], today)
                self.cards.reschedule(conn, user_id, card['id'], slot, due)
        return len(rows)

    def random_card(self, user_id, slot):
        self.schedule.validate_slot(slot)
        return self.cards.random(user_id, slot)

    def review_card(self, user_id, card_id, learned, today=None):
        if type(learned) is not bool:
            raise ValueError('The review result must be yes or no.')
        today = self.schedule.today(today)
        with self.cards.transaction() as conn:
            card = self.cards.lock_card(conn, user_id, card_id)
            if not card:
                raise ValueError('Card not found in my account.')
            slot, due = self.schedule.review(card['slot'], learned, today)
            return self.cards.record_review(conn, user_id, card_id, slot, due, today)

class ReviewController:

    def __init__(self, service, terminal):
        self.service = service
        self.terminal = terminal

    def review_cards(self, user_id):
        self.service.apply_overdue(user_id)
        counts = self.service.counts(user_id)
        print('Suggested slots with due cards:')
        suggestions = [f"{slot} ({counts[slot]['due']} due)" for slot in range(1, 6) if counts[slot]['due']]
        print(', '.join(suggestions) or 'No cards are due. I can still choose a slot to practice.')
        slot = self.terminal.choose_slot(allow_learned=False)
        if not slot:
            return
        card = self.service.random_card(user_id, slot)
        if not card:
            self.terminal.pause('This slot is empty.')
            return
        print(f"Question: {card['question']}")
        self.terminal.ask('Enter to reveal the answer: ')
        print(f"Question: {card['question']}\nAnswer: {card['answer']}")
        while True:
            learned = self.terminal.ask('Did I learn this card? (y/n, 0 to cancel): ').strip().lower()
            if learned == '0':
                return
            if learned in ('y', 'yes', 'n', 'no'):
                break
            print('Please enter y or n.')
        updated = self.service.review_card(user_id, card['id'], learned in ('y', 'yes'))
        self.terminal.pause(f"My card is now in slot {updated['slot']}. Due: {updated['due_at'] or 'Learned'}")

def _service():
    return ReviewService(CardRepository(Database()), ReviewSchedule())

def apply_overdue(user_id, today=None):
    return _service().apply_overdue(user_id, today)

def random_card(user_id, slot):
    return _service().random_card(user_id, slot)

def review_card(user_id, card_id, learned, today=None):
    return _service().review_card(user_id, card_id, learned, today)

def review_cards(user_id):
    return ReviewController(_service(), Terminal()).review_cards(user_id)
