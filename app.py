from flask import Flask
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///library.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

@app.route('/')
def home():
    return "Kütüphane Yönetim Sistemi Çalışıyor! (Veritabanı Bağlandı)"

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)