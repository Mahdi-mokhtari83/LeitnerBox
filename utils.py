import getpass
import os
import sys
from models import CardContent, ReviewSchedule

class Terminal:

    def clear_screen(self):
        if sys.stdout.isatty() and os.getenv('LEITNER_NO_CLEAR') != '1':
            os.system('cls' if os.name == 'nt' else 'clear')

    def ask(self, prompt, secret=False):
        try:
            return getpass.getpass(prompt) if secret else input(prompt)
        finally:
            self.clear_screen()

    def pause(self, message):
        print(message)
        self.ask('Enter to continue: ')

    def choose_slot(self, allow_learned=True):
        limit = 6 if allow_learned else 5
        value = self.ask(f'Slot (1-{limit}, 0 to return): ').strip()
        if not value.isdigit() or not 0 <= int(value) <= limit:
            raise ValueError('Invalid slot.')
        return int(value)

    def print_cards(self, cards):
        for index, card in enumerate(cards, 1):
            print(f"[{index}] - {card['question']} :: {card['answer']}")
        if not cards:
            print('This slot is empty.')

def clear_screen():
    return Terminal().clear_screen()

def ask(prompt, secret=False):
    try:
        return getpass.getpass(prompt) if secret else input(prompt)
    finally:
        clear_screen()

def pause(message):
    return Terminal().pause(message)

def choose_slot(allow_learned=True):
    return Terminal().choose_slot(allow_learned)

def print_cards(cards):
    return Terminal().print_cards(cards)

def valid_slot(slot):
    return ReviewSchedule.validate_slot(slot)

def parse_card(text):
    content = CardContent.parse(text)
    return (content.question, content.answer)
