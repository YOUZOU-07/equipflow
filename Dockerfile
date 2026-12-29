# Backend Flask
FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY wsgi.py .
COPY app app
COPY migrations migrations
RUN useradd --create-home appuser
USER appuser
EXPOSE 8000
# Migrations puis données de démo, puis serveur / migrate, seed, serve
CMD ["sh", "-c", "flask --app wsgi db upgrade && flask --app wsgi seed && gunicorn -b 0.0.0.0:8000 wsgi:app"]
