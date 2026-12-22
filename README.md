# Library Management System

Python, Flask ve SQLite kullanılarak geliştirilmiş; REST API uçlarına ve Bootstrap 5 tabanlı modern kart/modal arayüzüne sahip Kütüphane Yönetim Sistemi. Proje kapsamında otomatik testler (Pytest), Docker konteynerizasyonu, GitHub Actions CI pipeline ve Render üzerinde sürekli dağıtım (CD) süreçleri uygulanmıştır.

## Canlı Yayın

- **Uygulama (Dashboard):** https://library-management-2my7.onrender.com
- **Sağlık Kontrolü (Health Check):** https://library-management-2my7.onrender.com/health

> **Not:** Uygulama Render ücretsiz planı (0.1 CPU, 512 MB RAM) üzerinde barındırılmaktadır. Hareketsizlik sonrası ilk istekte uyanma süresi 50 saniye veya üzeri sürebilir; kalıcı disk desteği bulunmadığı için yeniden dağıtım sonrası SQLite verileri sıfırlanabilir.

## Özellikler

- **Modern Dashboard:** Özet KPI kartları, kart tabanlı kitap listeleme ve üye/kitap ekleme ile ödünç verme için modal pencereler (Jinja2 + Bootstrap 5).
- **Ödünç ve İade Kuralları:**
  - Aynı anda ödünçteki bir kitabın tekrar verilmesi engellenir.
  - Bir üye en fazla 3 kitap ödünç alabilir.
  - İade süresi 14 gündür; geciken her gün için 5 TL ceza hesaplanır (`/overdue`).
- **Otomatik Testler:** `conftest.py` ile bellek içi SQLite üzerinde çalışan toplam 13 Pytest testi (sağlık kontrolü, CRUD işlemleri, ödünç/iade kuralları, 3 kitap limiti ve gecikme cezası hesabı).
- **Docker & CI/CD:** `python:3.11-slim` tabanlı Docker imajı, `gunicorn` üretim sunucusu, `main` dalına her `push` / `pull_request` işleminde çalışan GitHub Actions pipeline ve Render üzerinde otomatik dağıtım.

## Teknoloji Yığını

- **Backend:** Python 3.11, Flask 3.1.2, Flask-SQLAlchemy 3.1.1, Gunicorn
- **Veritabanı:** SQLite
- **Arayüz:** Jinja2, Bootstrap 5
- **Test:** Pytest 9.2.0
- **DevOps & Bulut:** Docker, GitHub Actions, Render

## Proje Yapısı

```text
Library_Management/
├── .github/workflows/ci.yml   # GitHub Actions CI (Pytest + Docker build)
├── tests/                     # Pytest test dosyaları (conftest.py, test_borrow.py vb.)
├── templates/                 # Jinja2 + Bootstrap 5 arayüz şablonları
├── app.py                     # Flask uygulaması ve API / sayfa rotaları
├── models.py                  # SQLAlchemy veritabanı modelleri
├── requirements.txt           # Proje bağımlılıkları
├── Dockerfile                 # Üretim imajı tanımı (gunicorn + dinamik PORT)
├── .dockerignore              # İmaj dışı bırakılacak dosya/klasörler
└── README.md
```

## Temel API Uçları

| Yöntem | Uç Nokta    | Açıklama                                            |
| :----- | :---------- | :-------------------------------------------------- |
| `GET`  | `/`         | Kart tabanlı ana yönetim paneli (Dashboard)         |
| `GET`  | `/health`   | Uygulama sağlık kontrolü                            |
| `GET`  | `/books`    | Kayıtlı kitapları JSON olarak listeler              |
| `POST` | `/add_user` | Yeni üye ekler (`name`, `email`)                    |
| `POST` | `/add_book` | Yeni kitap ekler (`title`, `author`, `isbn`)        |
| `POST` | `/checkout` | Kitap ödünç verir (`user_id`, `book_id`)            |
| `POST` | `/return`   | Ödünçteki kitabı iade alır (`book_id`)              |
| `GET`  | `/overdue`  | 14 günü aşan gecikmiş ödünçleri ve cezalarını döner |

## Kurulum ve Çalıştırma

### 1. Lokal Ortam (Python)

```bash
git clone [https://github.com/EnesMucuk/Library_Management.git](https://github.com/EnesMucuk/Library_Management.git)
cd Library_Management
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Uygulama `http://127.0.0.1:5000` adresinde çalışır. Testleri çalıştırmak için:

```bash
pytest -v
```

### 2. Docker ile Çalıştırma

```bash
docker build -t library-app .
docker run -p 5000:5000 library-app
```

Tarayıcıdan `http://127.0.0.1:5000` adresine erişebilirsiniz.

## CI/CD Akışı

1. `main` dalına yapılan her `push` veya `pull_request`, `.github/workflows/ci.yml` dosyasını tetikler.
2. GitHub Actions üzerinde Python 3.11 ortamı hazırlanır, bağımlılıklar kurulur, `pytest -v` çalıştırılır ve `docker build -t library-app .` ile imaj derlemesi doğrulanır.
3. Render, `main` dalındaki güncel commit'i Docker çalışma ortamıyla derler ve `gunicorn` ile yayına alır.

## Geliştirici

- **Enes Mucuk** — [github.com/EnesMucuk](https://github.com/EnesMucuk)
