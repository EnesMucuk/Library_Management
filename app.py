from flask import Flask

app = Flask(__name__)

@app.route('/')
def home():
    return "Kütüphane Yönetim Sistemi Çalışıyor!"

if __name__ == '__main__':
    app.run(debug=True)