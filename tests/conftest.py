import os
import tempfile
from pathlib import Path

# Diese Zeilen laufen, bevor pytest die Testmodule importiert.
# db.py liest DB_PATH nur einmal beim Import, und app.py ruft beim Import
# sofort init_db() auf. Deshalb muss die Variable hier auf Modulebene gesetzt
# werden (ein Fixture käme zu spät). So landen Tests nie in der echten
# partizipation.db im Projektordner.
_TEST_DIR = Path(tempfile.mkdtemp(prefix="partizipation-test-"))
os.environ["DB_PATH"] = str(_TEST_DIR / "test.db")

import pytest  # noqa: E402  – erst nach dem Setzen von DB_PATH importieren

import db  # noqa: E402


# Fixtures in conftest.py stehen automatisch allen Testdateien zur Verfügung.

@pytest.fixture
def db_path(tmp_path):
    """Pfad zu einer frischen, leeren Test-Datenbank für jeden einzelnen Test."""
    path = tmp_path / "api.db"
    db.init_db(path)
    return path


@pytest.fixture
def client(db_path):
    """Test-Client, der in die Test-Datenbank schreibt statt in partizipation.db.

    Über app_module.app (nicht per `from app import app`), damit der Test mit
    importlib.reload in test_api.py kein veraltetes Flask-Objekt hinterlässt.
    """
    import app as app_module

    flask_app = app_module.app
    flask_app.config["TESTING"] = True
    flask_app.config["DB_PATH"] = db_path
    # Admin-Weg standardmäßig aus; Tests, die ihn brauchen, setzen ihn selbst.
    flask_app.config["ADMIN_KEY"] = None
    # Der Limit-Zähler liegt im Arbeitsspeicher und gilt für den ganzen
    # Testlauf. Ohne Reset würden sich alle Tests ein Kontingent teilen.
    app_module.limiter.reset()
    return flask_app.test_client()
