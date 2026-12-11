def test_home_page_loads(client):
    response = client.get('/')
    assert response.status_code == 200


def test_books_api_initially_empty(client):
    response = client.get('/books')
    assert response.status_code == 200
    assert response.get_json() == []