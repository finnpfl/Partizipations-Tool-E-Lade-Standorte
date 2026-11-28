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
