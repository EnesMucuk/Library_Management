from flask import Flask, request, jsonify, render_template, redirect, url_for, flash
from sqlalchemy import or_
from models import db, Book, User, Borrow
from datetime import datetime, timezone

app = Flask(__name__)
app.secret_key = 'library-secret-key'

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///library.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

@app.route('/')
def home():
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

    users = User.query.all()

    # Her üyenin aktif ödünç sayısını hesapla
    user_active_counts = {
        u.id: Borrow.query.filter_by(user_id=u.id, return_date=None).count()
        for u in users
    }

    # Özet kartları için istatistikler
    stats = {
        "total_books": Book.query.count(),
        "available_books": Book.query.filter_by(is_available=True).count(),
        "borrowed_books": Book.query.filter_by(is_available=False).count(),
        "total_users": len(users)
    }

    return render_template(
        'index.html',
        books=books,
        users=users,
        user_active_counts=user_active_counts,
        stats=stats,
        search=search
    )


@app.route('/web/add_user', methods=['POST'])
def web_add_user():
    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip()

    if not name or not email:
        flash("Lütfen ad soyad ve e-posta alanlarını doldurun.", "danger")
    elif User.query.filter_by(email=email).first():
        flash("Bu e-posta adresiyle kayıtlı bir üye zaten var!", "warning")
    else:
        db.session.add(User(name=name, email=email))
        db.session.commit()
        flash(f"'{name}' sisteme üye olarak eklendi.", "success")

    return redirect(url_for('home'))


@app.route('/web/delete_user/<int:user_id>', methods=['POST'])
def web_delete_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        flash("Üye bulunamadı.", "danger")
        return redirect(url_for('home'))

    active_borrows = Borrow.query.filter_by(user_id=user.id, return_date=None).count()
    if active_borrows > 0:
        flash(f"{user.name} adlı üyenin iade etmediği {active_borrows} kitap var, silinemez!", "danger")
    else:
        # Geçmiş (iade edilmiş) ödünç kayıtlarını temizleyip üyeyi sil
        Borrow.query.filter_by(user_id=user.id).delete()
        name = user.name
        db.session.delete(user)
        db.session.commit()
        flash(f"'{name}' üyelikten çıkarıldı.", "secondary")

    return redirect(url_for('home'))


@app.route('/web/add_book', methods=['POST'])
def web_add_book():
    title = request.form.get('title', '').strip()
    author = request.form.get('author', '').strip()
    isbn = request.form.get('isbn', '').strip()

    if not title or not author or not isbn:
        flash("Lütfen tüm alanları doldurun.", "danger")
    elif Book.query.filter_by(isbn=isbn).first():
        flash("Bu ISBN numarasına sahip bir kitap zaten mevcut!", "warning")
    else:
        new_book = Book(title=title, author=author, isbn=isbn)
        db.session.add(new_book)
        db.session.commit()
        flash(f"'{title}' başarıyla eklendi.", "success")

    return redirect(url_for('home'))


@app.route('/web/checkout/<int:book_id>', methods=['POST'])
def web_checkout(book_id):
    user_id = request.form.get('user_id', type=int)
    book = db.session.get(Book, book_id)
    user = db.session.get(User, user_id)

    if not book or not user:
        flash("Kitap veya kullanıcı bulunamadı.", "danger")
    elif not book.is_available:
        flash("Bu kitap şu an ödünç verilmiş durumda.", "warning")
    else:
        active_borrows = Borrow.query.filter_by(user_id=user.id, return_date=None).count()
        if active_borrows >= 3:
            flash(f"{user.name} maksimum ödünç alma limitine (3 kitap) ulaştı!", "danger")
        else:
            book.is_available = False
            db.session.add(Borrow(user_id=user.id, book_id=book.id))
            db.session.commit()
            flash(f"'{book.title}' kitabı {user.name} adlı kullanıcıya ödünç verildi.", "success")

    return redirect(url_for('home'))


@app.route('/web/return/<int:book_id>', methods=['POST'])
def web_return(book_id):
    book = db.session.get(Book, book_id)
    active_borrow = Borrow.query.filter_by(book_id=book_id, return_date=None).first()

    if book and active_borrow:
        active_borrow.return_date = datetime.now(timezone.utc)
        book.is_available = True
        db.session.commit()
        flash(f"'{book.title}' başarıyla iade edildi.", "info")
    else:
        flash("İade edilecek aktif bir ödünç kaydı bulunamadı.", "warning")

    return redirect(url_for('home'))


@app.route('/web/delete_book/<int:book_id>', methods=['POST'])
def web_delete_book(book_id):
    book = db.session.get(Book, book_id)
    if book and book.is_available:
        title = book.title
        db.session.delete(book)
        db.session.commit()
        flash(f"'{title}' silindi.", "secondary")
    else:
        flash("Ödünçte olan veya bulunamayan kitap silinemez.", "danger")

    return redirect(url_for('home'))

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

@app.route('/update_book/<int:book_id>', methods=['PUT'])
def update_book(book_id):
    book = db.session.get(Book, book_id)
    if not book:
        return jsonify({"error": "Kitap bulunamadı."}), 404

    data = request.get_json() or request.form

    if 'title' in data:
        book.title = data['title']
    if 'author' in data:
        book.author = data['author']
    if 'isbn' in data:
        existing = Book.query.filter(Book.isbn == data['isbn'], Book.id != book_id).first()
        if existing:
            return jsonify({"error": "Bu ISBN başka bir kitapta kullanılıyor."}), 409
        book.isbn = data['isbn']
    if 'is_available' in data:
        book.is_available = bool(data['is_available'])

    db.session.commit()

    return jsonify({
        "message": "Kitap başarıyla güncellendi.",
        "book": {
            "id": book.id,
            "title": book.title,
            "author": book.author,
            "isbn": book.isbn,
            "is_available": book.is_available
        }
    }), 200

@app.route('/delete_book/<int:book_id>', methods=['DELETE'])
def delete_book(book_id):
    book = db.session.get(Book, book_id)
    if not book:
        return jsonify({"error": "Kitap bulunamadı."}), 404

    db.session.delete(book)
    db.session.commit()

    return jsonify({"message": f"ID {book_id} numaralı kitap başarıyla silindi."}), 200

@app.route('/add_user', methods=['POST'])
def add_user():
    data = request.get_json() or request.form
    name = data.get('name')
    email = data.get('email')

    if not name or not email:
        return jsonify({"error": "name ve email alanları zorunludur."}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Bu email ile kayıtlı bir kullanıcı zaten var."}), 409

    new_user = User(name=name, email=email)
    db.session.add(new_user)
    db.session.commit()

    return jsonify({
        "message": "Kullanıcı başarıyla eklendi.",
        "user": {"id": new_user.id, "name": new_user.name, "email": new_user.email}
    }), 201


@app.route('/checkout', methods=['POST'])
def checkout_book():
    data = request.get_json() or request.form
    user_id = data.get('user_id')
    book_id = data.get('book_id')

    if not user_id or not book_id:
        return jsonify({"error": "user_id ve book_id zorunludur."}), 400

    user = db.session.get(User, user_id)
    book = db.session.get(Book, book_id)

    if not user:
        return jsonify({"error": "Kullanıcı bulunamadı."}), 404
    if not book:
        return jsonify({"error": "Kitap bulunamadı."}), 404
    if not book.is_available:
        return jsonify({"error": "Bu kitap şu an ödünç verilmiş durumda."}), 400

    # Maksimum 3 aktif kitap limiti kontrolü
    active_borrows = Borrow.query.filter_by(user_id=user.id, return_date=None).count()
    if active_borrows >= 3:
        return jsonify({"error": "Kullanıcı maksimum ödünç alma limitine (3 kitap) ulaştı."}), 400

    book.is_available = False
    borrow = Borrow(user_id=user.id, book_id=book.id)
    db.session.add(borrow)
    db.session.commit()

    return jsonify({
        "message": "Kitap başarıyla ödünç verildi.",
        "borrow": {
            "id": borrow.id,
            "user_id": borrow.user_id,
            "book_id": borrow.book_id,
            "borrow_date": borrow.borrow_date.isoformat()
        }
    }), 201
    
@app.route('/return', methods=['POST'])
def return_book():
    data = request.get_json() or request.form
    book_id = data.get('book_id')

    if not book_id:
        return jsonify({"error": "book_id alanı zorunludur."}), 400

    book = db.session.get(Book, book_id)
    if not book:
        return jsonify({"error": "Kitap bulunamadı."}), 404

    active_borrow = Borrow.query.filter_by(book_id=book.id, return_date=None).first()
    if not active_borrow:
        return jsonify({"error": "Bu kitap için aktif bir ödünç kaydı bulunamadı."}), 400

    active_borrow.return_date = datetime.now(timezone.utc)
    book.is_available = True
    db.session.commit()

    return jsonify({
        "message": "Kitap başarıyla iade edildi.",
        "borrow": {
            "id": active_borrow.id,
            "user_id": active_borrow.user_id,
            "book_id": active_borrow.book_id,
            "borrow_date": active_borrow.borrow_date.isoformat(),
            "return_date": active_borrow.return_date.isoformat()
        }
    }), 200


LOAN_PERIOD_DAYS = 14
DAILY_FINE_TL = 5

@app.route('/overdue', methods=['GET'])
def get_overdue_books():
    active_borrows = Borrow.query.filter_by(return_date=None).all()
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    overdue_list = []

    for borrow in active_borrows:
        borrow_date = borrow.borrow_date.replace(tzinfo=None)
        days_passed = (now - borrow_date).days

        if days_passed > LOAN_PERIOD_DAYS:
            overdue_days = days_passed - LOAN_PERIOD_DAYS
            fine = overdue_days * DAILY_FINE_TL
            overdue_list.append({
                "borrow_id": borrow.id,
                "user_id": borrow.user_id,
                "user_name": borrow.user.name,
                "book_id": borrow.book_id,
                "book_title": borrow.book.title,
                "borrow_date": borrow.borrow_date.isoformat(),
                "overdue_days": overdue_days,
                "fine_tl": fine
            })

    return jsonify({
        "overdue_count": len(overdue_list),
        "overdue_books": overdue_list
    }), 200
    
@app.route('/health', methods=['GET'])
def health():
    return {"status": "ok"}, 200


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(host='0.0.0.0', port=5000, debug=True)