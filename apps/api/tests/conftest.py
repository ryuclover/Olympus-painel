import sys
from pathlib import Path

import pytest

API_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = API_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from olympus_api import create_app  # noqa: E402
from olympus_api.config import Settings  # noqa: E402
from olympus_api.core import db  # noqa: E402


@pytest.fixture(autouse=True)
def isolated_db(tmp_path):
    """Redireciona todo teste para um banco SQLite efêmero em tmp_path."""
    db_file = tmp_path / "test_olympus.db"
    db.configurar_banco(db_file)
    with db.session() as conn:
        db.preparar_banco(conn)
    yield db_file


@pytest.fixture
def flask_app(isolated_db):
    app = create_app(Settings(db_path=isolated_db, debug=False))
    app.config["TESTING"] = True
    return app


@pytest.fixture
def client(flask_app):
    with flask_app.test_client() as test_client:
        yield test_client
