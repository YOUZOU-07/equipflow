import pytest

from app import create_app, db
from app.seed import seed

PASSWORD = "test-" + "password"


@pytest.fixture
def app():
    app = create_app({"TESTING": True, "SECRET_KEY": "test-only", "WTF_CSRF_ENABLED": False,
                      "SQLALCHEMY_DATABASE_URI": "sqlite://"})
    with app.app_context():
        db.create_all()
        seed(PASSWORD)
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def login(client):
    def _login(role):
        return client.post("/login", data={"email": f"{role}@equipflow.ma", "password": PASSWORD})

    return _login
