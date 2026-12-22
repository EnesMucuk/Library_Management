# Uygulama Mimarisi ve Veri Modeli

Bu doküman, **Library Management System** projesinin katmanlı mimarisini, bileşenler arası veri akışını, ilişkisel veri modelini ve CI/CD dağıtım yapısını özetlemektedir.

## 1. Yüksek Seviye Mimari

Uygulama, tek bir Docker konteyneri içinde çalışan katmanlı bir Flask web uygulamasıdır. İstemci istekleri canlı ortamda **Gunicorn** WSGI sunucusu üzerinden karşılanır.

```text
[ Kullanıcı / Tarayıcı / REST İstemcisi ]
                  │
                  ▼  (HTTP / JSON / HTML)
[ Render PaaS: Gunicorn (0.0.0.0:${PORT:-5000}) ]
                  │
                  ▼
[ Flask Uygulaması (app.py) ]
   ├── Arayüz Katmanı: Jinja2 + Bootstrap 5 (templates/)
   └── API Katmanı: /books, /add_book, /update_book, /delete_book,
                    /add_user, /checkout, /return, /overdue, /health
                  │
                  ▼
[ ORM Katmanı: Flask-SQLAlchemy (models.py) ]
                  │
                  ▼
[ Veritabanı Katmanı: SQLite ]
```

## 2. Temel Bileşenler

- **`app.py`**: Flask uygulamasının giriş noktasıdır. Sayfa yönlendirmelerini, REST API uçlarını, iş kurallarını (müsaitlik, 3 kitap limiti, 14 gün gecikme / günlük 5 TL ceza) ve `/health` sağlık kontrolünü barındırır.
- **`models.py`**: SQLAlchemy veritabanı nesnesini (`db`) ve `Book`, `User`, `Borrow` modellerini tanımlar.
- **`templates/`**: Bootstrap 5 ve Jinja2 tabanlı kullanıcı arayüzü şablonlarını içerir (kart tabanlı dashboard, modal ödünç verme ve flash bildirimleri).
- **`tests/`**: Bellek içi SQLite üzerinde çalışan 13 adet Pytest birim ve entegrasyon testini içerir (`test_app.py`, `test_crud.py`, `test_borrow.py`).
- **`Dockerfile` & `.dockerignore`**: `python:3.11-slim` taban imajını, dinamik `PORT` yapısını ve sunucu kalkmadan `db.create_all()` çalıştıran Gunicorn başlangıç komutunu tanımlar.
- **`.github/workflows/ci.yml`**: `main` dalına her `push` ve `pull_request` işleminde `pytest -v` testlerini ve `docker build -t library-app .` derlemesini otomatik olarak çalıştırır.

## 3. Veri Modeli (`models.py`)

Veritabanında üç ilişkisel tablo yer almaktadır:

### `books` (`Book`)
| Alan | Tip | Kısıtlar | Açıklama |
| :--- | :--- | :--- | :--- |
| `id` | Integer | Primary Key | Kitabın benzersiz kimliği |
| `title` | String(150) | Not Null | Kitap adı |
| `author` | String(100) | Not Null | Yazar adı |
| `isbn` | String(20) | Unique, Not Null | Benzersiz ISBN numarası |
| `is_available` | Boolean | Default `True`, Not Null | Ödünç alınabilirlik durumu |

### `users` (`User`)
| Alan | Tip | Kısıtlar | Açıklama |
| :--- | :--- | :--- | :--- |
| `id` | Integer | Primary Key | Üyenin benzersiz kimliği |
| `name` | String(100) | Not Null | Üye adı soyadı |
| `email` | String(120) | Unique, Not Null | Benzersiz e-posta adresi |

### `borrows` (`Borrow`)
| Alan | Tip | Kısıtlar | Açıklama |
| :--- | :--- | :--- | :--- |
| `id` | Integer | Primary Key | Ödünç kaydının benzersiz kimliği |
| `user_id` | Integer | Foreign Key (`users.id`), Not Null | Kitabı ödünç alan üye |
| `book_id` | Integer | Foreign Key (`books.id`), Not Null | Ödünç alınan kitap |
| `borrow_date` | DateTime | Default UTC now, Not Null | Ödünç alma tarihi |
| `return_date` | DateTime | Nullable | İade tarihi (`NULL` ise aktif ödünç) |

### İlişkiler
- Bir **`Book`**, birden fazla **`Borrow`** kaydına sahip olabilir (**1-to-N**).
- Bir **`User`**, birden fazla **`Borrow`** kaydına sahip olabilir (**1-to-N**).

## 4. CI/CD ve Dağıtım Akışı

1. Geliştirici değişiklikleri GitHub `main` dalına gönderir (`git push origin main`).
2. **GitHub Actions** otomatik olarak tetiklenir; bağımlılıkları kurar, 13 Pytest testini çalıştırır ve Docker imajını derleyerek doğrular.
3. **Render**, `Dockerfile` kullanarak imajı derler, veritabanı tablolarını oluşturur ve Gunicorn (`WEB_CONCURRENCY=1`, dinamik `PORT`) ile canlıya alır.
4. Erişilebilirlik `GET /health` (`{"status":"ok"}`) ucu üzerinden doğrulanır.

> **Kısıt:** Render ücretsiz planı kalıcı disk desteklemediği için servisin yeniden dağıtımı veya yeniden başlatılması sonrası SQLite verileri sıfırlanabilir.