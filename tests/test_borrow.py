from datetime import datetime, timedelta, timezone
from app import app, db
from models import Borrow


def create_user_and_books(client, book_count=1):
    user_res = client.post('/add_user', json={
        "name": "Test Üye",
        "email": "uye@test.com"
    })
    user_id = user_res.get_json()["user"]["id"]

    book_ids = []
    for i in range(book_count):
        book_res = client.post('/add_book', json={
            "title": f"Kitap {i + 1}",
            "author": f"Yazar {i + 1}",
            "isbn": f"ISBN-100{i}"
        })
        book_ids.append(book_res.get_json()["book"]["id"])

    return user_id, book_ids


def test_checkout_and_unavailable_book(client):
    user_id, book_ids = create_user_and_books(client, book_count=1)
    book_id = book_ids[0]

    # İlk ödünç alma başarılı olmalı
    res1 = client.post('/checkout', json={"user_id": user_id, "book_id": book_id})
    assert res1.status_code == 201

    # Aynı kitap zaten ödünçte olduğu için tekrar verilememeli
    res2 = client.post('/checkout', json={"user_id": user_id, "book_id": book_id})
    assert res2.status_code == 400


def test_max_borrow_limit_three_books(client):
    user_id, book_ids = create_user_and_books(client, book_count=4)

    # İlk 3 kitap sorunsuz ödünç verilmeli
    for i in range(3):
        res = client.post('/checkout', json={"user_id": user_id, "book_id": book_ids[i]})
        assert res.status_code == 201

    # 4. kitapta limit (3 kitap) hatası dönmeli
    res4 = client.post('/checkout', json={"user_id": user_id, "book_id": book_ids[3]})
    assert res4.status_code == 400


def test_return_book_and_reborrow(client):
    user_id, book_ids = create_user_and_books(client, book_count=1)
    book_id = book_ids[0]

    client.post('/checkout', json={"user_id": user_id, "book_id": book_id})

    # İade başarılı olmalı
    ret_res = client.post('/return', json={"book_id": book_id})
    assert ret_res.status_code == 200

    # Zaten iade edilmiş kitap tekrar iade edilememeli
    ret_again = client.post('/return', json={"book_id": book_id})
    assert ret_again.status_code == 400

    # İade sonrası kitap tekrar müsait olup ödünç verilebilmeli
    reborrow = client.post('/checkout', json={"user_id": user_id, "book_id": book_id})
    assert reborrow.status_code == 201


def test_overdue_and_fine_calculation(client):
    user_id, book_ids = create_user_and_books(client, book_count=1)
    book_id = book_ids[0]

    checkout_res = client.post('/checkout', json={"user_id": user_id, "book_id": book_id})
    borrow_id = checkout_res.get_json()["borrow"]["id"]

    # Ödünç tarihini 20 gün geriye çek (14 gün süre -> 6 gün gecikme -> 30 TL ceza)
    with app.app_context():
        borrow = db.session.get(Borrow, borrow_id)
        borrow.borrow_date = datetime.now(timezone.utc) - timedelta(days=20)
        db.session.commit()

    overdue_res = client.get('/overdue')
    assert overdue_res.status_code == 200
    data = overdue_res.get_json()
    assert data["overdue_count"] == 1
    assert data["overdue_books"][0]["overdue_days"] == 6
    assert data["overdue_books"][0]["fine_tl"] == 30