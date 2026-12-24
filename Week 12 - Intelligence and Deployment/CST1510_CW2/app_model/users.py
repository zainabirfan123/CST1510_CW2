import sqlite3

import bcrypt


def generate_hash(password):
    """Turn a password into a bcrypt hash (returned as text)."""
    byte_password = password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(byte_password, salt)
    return hashed.decode("utf-8")


def is_valid_hash(password, hashed):
    """True if the password matches the stored hash."""
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


class UserManager:
    """Register, authenticate, and maintain users in a database."""

    def __init__(self, conn):
        self.conn = conn

    def add_user(self, username, password_hash, role="user"):
        """Insert one user. Raises IntegrityError if the username is taken."""
        cur = self.conn.cursor()
        cur.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            (username, password_hash, role),
        )
        self.conn.commit()

    def get_user(self, username):
        """Return a user's row, or None if the user does not exist."""
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM users WHERE username = ?", (username,))
        return cur.fetchone()

    def get_all_users(self):
        """Return every user row."""
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM users")
        return cur.fetchall()

    def update_role(self, username, new_role):
        """Update one user's role."""
        cur = self.conn.cursor()
        cur.execute(
            "UPDATE users SET role = ? WHERE username = ?",
            (new_role, username),
        )
        self.conn.commit()

    def delete_user(self, username):
        """Delete one user."""
        cur = self.conn.cursor()
        cur.execute("DELETE FROM users WHERE username = ?", (username,))
        self.conn.commit()

    def register_user(self, username, password):
        """Add a new user and return (success, message)."""
        username = username.strip()
        if username == "":
            return False, "Username cannot be empty."
        if len(password) < 8:
            return False, "Password must be at least 8 characters."
        try:
            self.add_user(username, generate_hash(password))
        except sqlite3.IntegrityError:
            return False, "That username is already taken."
        return True, "Registered. You can log in now."

    def login_user(self, username, password):
        """Check credentials and return (success, message)."""
        user = self.get_user(username.strip())
        if user is not None and is_valid_hash(password, user[2]):
            return True, "Welcome back!"
        return False, "Wrong username or password."

    def migrate_users_file(self, path):
        """Copy users from the legacy users.txt file and return the count."""
        if not path.exists():
            return 0
        added = 0
        with open(path, "r") as file:
            for line in file:
                name, password_hash = line.strip().split(",", 1)
                if self.get_user(name) is None:
                    self.add_user(name, password_hash)
                    added += 1
        return added


def add_user(conn, username, password_hash, role="user"):
    return UserManager(conn).add_user(username, password_hash, role)


def get_user(conn, username):
    return UserManager(conn).get_user(username)


def get_all_users(conn):
    return UserManager(conn).get_all_users()


def update_role(conn, username, new_role):
    return UserManager(conn).update_role(username, new_role)


def delete_user(conn, username):
    return UserManager(conn).delete_user(username)


def register_user(conn, username, password):
    return UserManager(conn).register_user(username, password)


def login_user(conn, username, password):
    return UserManager(conn).login_user(username, password)


def migrate_users_file(conn, path):
    return UserManager(conn).migrate_users_file(path)
