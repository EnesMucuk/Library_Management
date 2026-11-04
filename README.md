# Library_Management# Kütüphane Yönetim Sistemi (Library Management)

Bu proje, Bulut ve DevOps süreçlerini Agile (Kanban) metodolojisiyle uygulamak amacıyla geliştirilen bir Kütüphane Yönetim Sistemidir.

## Kullanılan Teknolojiler

- **Backend:** Python, Flask
- **Veritabanı:** SQLite
- **DevOps & Cloud:** Git, GitHub Actions, Docker, Render/Railway

## Temel Fonksiyonlar

1. **Kitap Kaydı:** Sisteme yeni kitap ekleme.
2. **Ödünç Verme:** Mevcut kitabı bir kullanıcıya ödünç verme.
3. **İade:** Ödünç verilen kitabı geri alma.
4. **Gecikme Kontrolü:** İade süresi geçen kitapların tespiti.

## Kurulum ve Çalıştırma (Lokal Ortam)

1. Depoyu klonlayın:
   `git clone https://github.com/EnesMucuk/Library_Management.git`
2. Sanal ortamı oluşturun ve aktif edin:
   `python -m venv venv`
   `venv\Scripts\activate`
3. Gerekli kütüphaneleri yükleyin:
   `pip install -r requirements.txt`
4. Uygulamayı başlatın:
   `python app.py`
