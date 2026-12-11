from database import Database
from repositories import UserRepository
from security import PasswordHasher
from utils import Terminal

class AuthService:

    def __init__(self, users, hasher):
        self.users = users
        self.hasher = hasher

    def register(self, username, password):
        username = username.strip()
        if not username or len(username) > 100:
            raise ValueError('Username must contain 1 to 100 characters.')
        if not password.strip():
            raise ValueError('Password cannot be empty.')
        return self.users.create(username, self.hasher.hash_password(password))

    def login(self, username, password):
        user = self.users.find(username.strip())
        if user and self.hasher.verify_password(password, user['password_hash']):
            return {'id': user['id'], 'username': user['username']}
        if user is None:
            self.hasher.hash_password(password)
        return None

class AuthController:

    def __init__(self, service, terminal):
        self.service = service
        self.terminal = terminal

    def register_user(self):
        username = self.terminal.ask('Username: ')
        password = self.terminal.ask('Password: ', secret=True)
        user = self.service.register(username, password)
        self.terminal.pause('My account was created. I can now log in.')
        return user

    def login_user(self):
        username = self.terminal.ask('Username: ')
        password = self.terminal.ask('Password: ', secret=True)
        user = self.service.login(username, password)
        if user is None:
            self.terminal.pause('Invalid username or password.')
        return user

def _service():
    return AuthService(UserRepository(Database()), PasswordHasher())

def register(username, password):
    return _service().register(username, password)

def login(username, password):
    return _service().login(username, password)

def register_user():
    return AuthController(_service(), Terminal()).register_user()

def login_user():
    return AuthController(_service(), Terminal()).login_user()
