from flask import Flask, request, jsonify
from sqlalchemy import or_
from models import db, Book, User, Borrow

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///library.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

@app.route('/')
def home():
    return "Kütüphane Yönetim Sistemi Çalışıyor!"

@app.route('/add_book', methods=['POST'])
def add_book():
    data = request.get_json() or request.form

    title = data.get('title')
    author = data.get('author')
    isbn = data.get('isbn')

    if not title or not author or not isbn:
        return jsonify({"error": "title, author ve isbn alanları zorunludur."}), 400

    if Book.query.filter_by(isbn=isbn).first():
        return jsonify({"error": "Bu ISBN numarasına sahip bir kitap zaten mevcut."}), 409

    new_book = Book(title=title, author=author, isbn=isbn)
    db.session.add(new_book)
    db.session.commit()

    return jsonify({
        "message": "Kitap başarıyla eklendi.",
        "book": {
            "id": new_book.id,
            "title": new_book.title,
            "author": new_book.author,
            "isbn": new_book.isbn,
            "is_available": new_book.is_available
        }
    }), 201
    
@app.route('/books', methods=['GET'])
def get_books():
    search = request.args.get('q', '').strip()

    if search:
        books = Book.query.filter(
            or_(
                Book.title.ilike(f'%{search}%'),
                Book.author.ilike(f'%{search}%')
            )
        ).all()
    else:
        books = Book.query.all()

    result = [
        {
            "id": book.id,
            "title": book.title,
            "author": book.author,
            "isbn": book.isbn,
            "is_available": book.is_available
        }
        for book in books
    ]
    return jsonify(result), 200

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)