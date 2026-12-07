from database import Database
from models import CardContent, ReviewSchedule
from repositories import CardRepository
from utils import Terminal

class BoxService:

    def __init__(self, cards, schedule):
        self.cards = cards
        self.schedule = schedule

    def create_card(self, user_id, text, today=None):
        return self.cards.create(user_id, CardContent.parse(text), self.schedule.due(1, today))

    def counts(self, user_id, today=None):
        return self.cards.counts(user_id, self.schedule.today(today))

    def list_cards(self, user_id, slot):
        self.schedule.validate_slot(slot)
        return self.cards.list_cards(user_id, slot)

class BoxController:

    def __init__(self, service, terminal):
        self.service = service
        self.terminal = terminal

    def show_box(self, user_id):
        counts = self.service.counts(user_id)
        for slot, count in counts.items():
            interval = f'every {self.service.schedule.intervals[slot]} day(s)' if slot < 6 else 'Learned cards!'
            print(f"Slot {slot}: {interval} | Number of Cards: {count['total']} | Due: {count['due']}")
        slot = self.terminal.choose_slot()
        if slot:
            print(f'== SLOT {slot} CARDS ==========')
            self.terminal.print_cards(self.service.list_cards(user_id, slot))
            self.terminal.ask('Enter 0 to return: ')

    def add_card(self, user_id):
        card = self.service.create_card(user_id, self.terminal.ask('Enter Question :: Answer: '))
        self.terminal.pause(f"My card #{card['id']} was added to slot 1. Due: {card['due_at']}")

def _service():
    return BoxService(CardRepository(Database()), ReviewSchedule())

def create_card(user_id, text, today=None):
    return _service().create_card(user_id, text, today)

def box_counts(user_id, today=None):
    return _service().counts(user_id, today)

def list_cards(user_id, slot):
    return _service().list_cards(user_id, slot)

def show_box(user_id):
    return BoxController(_service(), Terminal()).show_box(user_id)

def add_card(user_id):
    return BoxController(_service(), Terminal()).add_card(user_id)
