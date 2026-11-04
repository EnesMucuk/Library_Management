# Kütüphane Yönetim Sistemi - Detaylı Yazılım Gereksinim Şartnamesi (SRS)

## 1. Projenin Amacı ve Kapsamı

Bu proje, modern yazılım mühendisliği pratiklerini (Agile, CI/CD, Konteynerizasyon ve Bulut Bilişim) uçtan uca uygulamak amacıyla geliştirilen tam teşekküllü bir Kütüphane Yönetim Sistemidir. Amaç, yalnızca çalışan bir web uygulaması geliştirmek değil, uygulamanın yaşam döngüsünü (SDLC) DevOps standartlarında yönetmektir.

## 2. Kullanıcı Rolleri ve Yetkilendirme

Sistem, veri güvenliğini sağlamak için rol tabanlı erişim kontrolü (RBAC) prensibiyle çalışacaktır:

- **Sistem Yöneticisi (Admin):** Uygulama ayarlarını yapılandırma, veritabanı yedekleme, kütüphaneci hesapları oluşturma ve sistem loglarını (hata kayıtları) izleme yetkilerine sahiptir.
- **Kütüphaneci (Librarian):** Fiziksel kütüphane operasyonlarını yönetir. Kitap ekleme/silme, üye onaylama, ödünç/iade işlemlerini manuel tamamlama ve gecikme cezalarını takip etme yetkilerine sahiptir.
- **Kayıtlı Üye (Member):** Kendi profiline giriş yapabilir, aktif ödünç aldığı kitapları görebilir, iade tarihlerini takip edebilir ve dijital katalogda arama yapabilir.
- **Ziyaretçi (Guest):** Sisteme üye olmadan sadece kütüphane kataloğunu görüntüleyebilir ve kitapların anlık müsaitlik durumunu sorgulayabilir.

## 3. Fonksiyonel Gereksinimler (Functional Requirements)

### 3.1. Katalog ve Envanter Yönetimi

- Sisteme yeni bir kitap eklenirken şu veriler zorunlu tutulacaktır: `Kitap Adı, Yazar Adı, ISBN Numarası, Yayınevi, Yayın Yılı, Kategori ve Stok Adedi`.
- Aynı kitaptan birden fazla kopya eklenebilmeli ve her kopyanın fiziksel durumu (Sağlam, Yıpranmış, Kayıp) ayrı takip edilebilmelidir.
- Kitaplar kategorilere veya yazar adlarına göre filtrelenebilmeli, dinamik bir arama çubuğu üzerinden anahtar kelime ile bulunabilmelidir.

### 3.2. Ödünç Verme (Checkout) ve İade (Return) Modülü

- Kütüphaneci, sistem üzerinden bir üyenin kimlik numarasını ve kitabın ID'sini girerek ödünç verme işlemini başlatabilmelidir.
- Sadece stokta durumu "Müsait" olan kitaplar ödünç verilebilir.
- Bir üye aynı anda en fazla 3 kitap ödünç alabilir. Limiti dolan üyelere sistem otomatik kısıtlama (block) koymalıdır.
- Standart ödünç alma süresi 15 gündür.
- İade işlemi gerçekleştirildiğinde kitabın stok durumu eşzamanlı olarak "Müsait" konumuna çekilmelidir.

### 3.3. Gecikme, Ceza ve Bildirim Sistemi

- Sistem, iade tarihi geçen kitapları her gün arka planda otomatik olarak tespit etmeli ve "Gecikenler (Overdue)" tablosuna eklemelidir.
- Teslim tarihi geçen her gün için sisteme önceden tanımlanmış bir gecikme puanı/cezası üyeye yansıtılmalıdır.
- Gecikmesi olan üyenin yeni kitap ödünç alması, elindeki gecikmiş kitabı iade edene kadar sistem tarafından engellenmelidir.

## 4. Fonksiyonel Olmayan Gereksinimler (Non-Functional Requirements)

- **Performans:** Uygulama arayüzü yanıt süresi maksimum 500ms olmalıdır. Veritabanı sorguları ORM üzerinden optimize edilmelidir.
- **Güvenlik:** Kullanıcı parolaları veritabanında düz metin olarak değil, `bcrypt` veya `Werkzeug` kütüphaneleri kullanılarak şifrelenmiş (hash'lenmiş) olarak tutulacaktır. Form girişleri SQL Injection ve XSS saldırılarına karşı sanitize edilecektir.
- **Kullanılabilirlik:** Web arayüzü mobil cihazlara uyumlu (Responsive) olmalı ve Bootstrap 5 grid sistemi kullanılarak tasarlanmalıdır.

## 5. Teknik Mimari ve Altyapı

- **Backend:** Python 3.10+ ve Flask Framework
- **Frontend:** HTML5, CSS3, Jinja2 Template Engine, Bootstrap 5
- **Veritabanı:** Geliştirme (Development) ortamında `SQLite`, ilişkisel veri modellemesi için `Flask-SQLAlchemy`.

## 6. DevOps, Bulut ve Sürekli Entegrasyon (CI/CD) Süreçleri

Bu proje modern DevOps hatlarına (Pipeline) uygun olarak aşağıdaki adımlarla geliştirilecektir:

- **Versiyon Kontrol ve Kod Yönetimi (Git/GitHub):**
  - Proje `main` dalı üzerinden yürütülecek olup, her yeni özellik ayrı bir `feature/*` dalında geliştirilecek ve Pull Request (PR) ile birleştirilecektir.
  - İlerleme süreci GitHub Kanban panosu üzerinden Agile pratikleriyle yönetilecektir.
- **Otomatik Testler (Automated Testing):**
  - Uygulamanın kritik modülleri (ödünç verme kısıtlamaları, hesaplama algoritmaları) için `pytest` veya `unittest` kütüphaneleri ile birim (unit) testleri yazılacaktır.
- **Sürekli Entegrasyon (Continuous Integration - CI):**
  - Depoya yapılan her _push_ ve _pull request_ işleminde `GitHub Actions` tetiklenecektir. Bu CI pipeline'ı projeyi derleyecek, bağımlılıkları kuracak ve yazılan testleri otomatik olarak çalıştıracaktır.
- **Konteynerizasyon (Docker):**
  - Uygulamanın işletim sisteminden bağımsız her ortamda aynı şekilde çalışmasını garantilemek için bir `Dockerfile` yazılacaktır.
  - Gereksinimler (`requirements.txt`) container içerisine izole bir şekilde kurulacaktır.
- **Sürekli Dağıtım ve Bulut (CD & Cloud Deployment):**
  - Başarıyla test edilen ve Docker imajı oluşturulan kodlar, `Render`, `Railway` veya `Heroku` gibi bir Platform as a Service (PaaS) bulut ortamına otomatik olarak (Continuous Deployment) dağıtılacaktır.
  - Sistem sağlığını kontrol etmek amacıyla bulut platformu üzerinden HTTP 200 dönen bir `/health` end-point'i tanımlanacak ve Application Logs (Uygulama Logları) panel üzerinden sürekli izlenecektir.
