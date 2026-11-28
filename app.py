from flask import Flask

from db import init_db

app = Flask(__name__)

# Legt die Datenbank beim Start an, falls sie fehlt (läuft beim Import,
# also auch unter der WSGI-Datei auf PythonAnywhere).
init_db()

@app.route('/')
def index():
    return "Dieses Projekt heißt: \"Partizipations-Tool\""


@app.route('/health')
def health():
    return {"status": "ok"}
