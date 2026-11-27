from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Book(db.Model):
    __tablename__ = 'books'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    author = db.Column(db.String(100), nullable=False)
    isbn = db.Column(db.String(20), unique=True, nullable=False)
    is_available = db.Column(db.Boolean, default=True, nullable=False)

    borrows = db.relationship('Borrow', backref='book', lazy=True)

    def __repr__(self):
        return f"<Book {self.title}>"

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)

    borrows = db.relationship('Borrow', backref='user', lazy=True)

    def __repr__(self):
        return f"<User {self.name}>"

class Borrow(db.Model):
    __tablename__ = 'borrows'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    borrow_date = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    return_date = db.Column(db.DateTime, nullable=True)

    def __repr__(self):
        return f"<Borrow User:{self.user_id} Book:{self.book_id}>"