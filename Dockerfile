FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["sh", "-c", "python -c 'from app import app, db; import models; app.app_context().push(); db.create_all()' && exec gunicorn --bind 0.0.0.0:${PORT:-5000} app:app"]