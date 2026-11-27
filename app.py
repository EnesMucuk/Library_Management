from flask import Flask
from models import db, Book, User, Borrow

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///library.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

@app.route('/')
def home():
    return "Kütüphane Yönetim Sistemi Çalışıyor! (Veritabanı ve Modeller Hazır)"

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)