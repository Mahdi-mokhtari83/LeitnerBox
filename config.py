from database import Database
from models import CardContent, ReviewSchedule
from repositories import CardRepository
from utils import Terminal

class CardService:

    def __init__(self, cards):
        self.cards = cards

    def list_cards(self, user_id, slot):
        ReviewSchedule.validate_slot(slot)
        return self.cards.list_cards(user_id, slot)

    def edit_card(self, user_id, card_id, text):
        return self.cards.edit(user_id, card_id, CardContent.parse(text))

    def delete_card(self, user_id, card_id):
        return self.cards.delete(user_id, card_id)

class CardController:

    def __init__(self, service, terminal):
        self.service = service
        self.terminal = terminal

    def modify_card(self, user_id):
        slot = self.terminal.choose_slot()
        if not slot:
            return
        cards = self.service.list_cards(user_id, slot)
        self.terminal.print_cards(cards)
        if not cards:
            self.terminal.pause('I have no card to modify here.')
            return
        selected = self.terminal.ask('Card number (0 to return): ').strip()
        if selected == '0':
            return
        if not selected.isdigit() or not 1 <= int(selected) <= len(cards):
            raise ValueError('Invalid card number.')
        card = cards[int(selected) - 1]
        print(f"{card['question']} :: {card['answer']}")
        action = self.terminal.ask('1) Delete  2) Edit  0) Return: ').strip()
        if action == '1':
            self.service.delete_card(user_id, card['id'])
            self.terminal.pause('My card was deleted.')
        elif action == '2':
            print(f"Current: {card['question']} :: {card['answer']}")
            self.service.edit_card(user_id, card['id'], self.terminal.ask('New Question :: Answer: '))
            self.terminal.pause('My card was updated.')
        elif action != '0':
            raise ValueError('Invalid action.')

def _service():
    return CardService(CardRepository(Database()))

def list_slot_cards(user_id, slot):
    return _service().list_cards(user_id, slot)

def edit_card(user_id, card_id, text):
    return _service().edit_card(user_id, card_id, text)

def delete_card(user_id, card_id):
    return _service().delete_card(user_id, card_id)

def modify_card(user_id):
    return CardController(_service(), Terminal()).modify_card(user_id)
