def test_add_book_success(client):
    response = client.post('/add_book', json={
        "title": "1984",
        "author": "George Orwell",
        "isbn": "978-0451524935"
    })
    assert response.status_code == 201
    data = response.get_json()
    assert data["book"]["title"] == "1984"
    assert data["book"]["is_available"] is True


def test_add_book_missing_fields(client):
    response = client.post('/add_book', json={
        "title": "Eksik Kitap"
    })
    assert response.status_code == 400


def test_add_book_duplicate_isbn(client):
    payload = {
        "title": "Hayvan Çiftliği",
        "author": "George Orwell",
        "isbn": "111-222-333"
    }
    client.post('/add_book', json=payload)
    response = client.post('/add_book', json=payload)
    assert response.status_code == 409


def test_get_and_search_books(client):
    client.post('/add_book', json={"title": "Suç ve Ceza", "author": "Dostoyevski", "isbn": "101"})
    client.post('/add_book', json={"title": "Sefiller", "author": "Victor Hugo", "isbn": "102"})

    all_books = client.get('/books').get_json()
    assert len(all_books) == 2

    search_res = client.get('/books?q=Dostoyevski')
    assert search_res.status_code == 200
    filtered = search_res.get_json()
    assert len(filtered) == 1
    assert filtered[0]["title"] == "Suç ve Ceza"


def test_update_book(client):
    create_res = client.post('/add_book', json={
        "title": "Eski Başlık",
        "author": "Yazar",
        "isbn": "555"
    })
    book_id = create_res.get_json()["book"]["id"]

    update_res = client.put(f'/update_book/{book_id}', json={
        "title": "Yeni Başlık"
    })
    assert update_res.status_code == 200
    assert update_res.get_json()["book"]["title"] == "Yeni Başlık"

    not_found_res = client.put('/update_book/999', json={"title": "Yok"})
    assert not_found_res.status_code == 404


def test_delete_book(client):
    create_res = client.post('/add_book', json={
        "title": "Silinecek Kitap",
        "author": "Yazar",
        "isbn": "777"
    })
    book_id = create_res.get_json()["book"]["id"]

    del_res = client.delete(f'/delete_book/{book_id}')
    assert del_res.status_code == 200

    del_again = client.delete(f'/delete_book/{book_id}')
    assert del_again.status_code == 404


def test_add_user_and_duplicate_email(client):
    res1 = client.post('/add_user', json={"name": "Enes", "email": "enes@test.com"})
    assert res1.status_code == 201

    res2 = client.post('/add_user', json={"name": "Enes 2", "email": "enes@test.com"})
    assert res2.status_code == 409