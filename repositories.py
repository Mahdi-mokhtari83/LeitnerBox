import psycopg

class UserRepository:

    def __init__(self, database):
        self.database = database

    def create(self, username, password_hash):
        try:
            with self.database.get_connection() as conn:
                return conn.execute('INSERT INTO users(username,password_hash) VALUES (%s,%s) RETURNING id,username', (username, password_hash)).fetchone()
        except psycopg.errors.UniqueViolation as exc:
            raise ValueError('This username is already registered.') from exc

    def find(self, username):
        with self.database.get_connection() as conn:
            return conn.execute('SELECT * FROM users WHERE username=%s', (username,)).fetchone()

class CardRepository:

    def __init__(self, database):
        self.database = database

    def transaction(self):
        return self.database.get_connection()

    def create(self, user_id, content, due):
        with self.transaction() as conn:
            return conn.execute('INSERT INTO cards(user_id,question,answer,slot,due_at) VALUES (%s,%s,%s,1,%s) RETURNING *', (user_id, content.question, content.answer, due)).fetchone()

    def counts(self, user_id, today):
        with self.transaction() as conn:
            rows = conn.execute('SELECT slot,count(*) AS total,count(*) FILTER (WHERE due_at <= %s) AS due FROM cards WHERE user_id=%s GROUP BY slot', (today, user_id)).fetchall()
        result = {slot: {'total': 0, 'due': 0} for slot in range(1, 7)}
        result.update({r['slot']: {'total': r['total'], 'due': r['due']} for r in rows})
        return result

    def list_cards(self, user_id, slot):
        with self.transaction() as conn:
            return conn.execute('SELECT * FROM cards WHERE user_id=%s AND slot=%s ORDER BY id', (user_id, slot)).fetchall()

    def edit(self, user_id, card_id, content):
        with self.transaction() as conn:
            card = conn.execute('UPDATE cards SET question=%s,answer=%s WHERE id=%s AND user_id=%s RETURNING *', (content.question, content.answer, card_id, user_id)).fetchone()
        if not card:
            raise ValueError('Card not found in my account.')
        return card

    def delete(self, user_id, card_id):
        with self.transaction() as conn:
            card = conn.execute('DELETE FROM cards WHERE id=%s AND user_id=%s RETURNING id', (card_id, user_id)).fetchone()
        if not card:
            raise ValueError('Card not found in my account.')

    def random(self, user_id, slot):
        with self.transaction() as conn:
            return conn.execute('SELECT * FROM cards WHERE user_id=%s AND slot=%s ORDER BY random() LIMIT 1', (user_id, slot)).fetchone()

    def lock_card(self, conn, user_id, card_id):
        return conn.execute('SELECT * FROM cards WHERE id=%s AND user_id=%s FOR UPDATE', (card_id, user_id)).fetchone()

    def lock_overdue(self, conn, user_id, cutoff):
        return conn.execute('SELECT id,slot FROM cards WHERE user_id=%s AND slot<6 AND due_at < %s FOR UPDATE', (user_id, cutoff)).fetchall()

    def reschedule(self, conn, user_id, card_id, slot, due):
        conn.execute('UPDATE cards SET slot=%s,due_at=%s WHERE id=%s AND user_id=%s', (slot, due, card_id, user_id))

    def record_review(self, conn, user_id, card_id, slot, due, today):
        return conn.execute('UPDATE cards SET slot=%s,due_at=%s,last_reviewed_at=%s WHERE id=%s AND user_id=%s RETURNING *', (slot, due, today, card_id, user_id)).fetchone()
