from app import db
from app.models import User


def test_login_required(client):
    assert client.get("/").status_code == 302


def test_bad_password(client):
    page = client.post("/login", data={"email": "admin@equipflow.ma", "password": "x"})
    assert "Identifiants incorrects" in page.get_data(as_text=True)


def test_open_redirect_blocked(client):
    from tests.conftest import PASSWORD

    response = client.post("/login?next=https://example.com",
                           data={"email": "user@equipflow.ma", "password": PASSWORD})
    assert response.location == "/"


def test_register_cannot_choose_role(client):
    client.post("/register", data={"name": "N", "email": "n@x.ma", "password": "12345678", "role": "admin"})
    assert db.session.query(User).filter_by(email="n@x.ma").one().role == "user"


def test_register_rejects_short_password(client):
    client.post("/register", data={"name": "N", "email": "s@x.ma", "password": "123"})
    assert db.session.query(User).filter_by(email="s@x.ma").count() == 0


def test_logout(client, login):
    login("user")
    assert client.post("/logout").status_code == 302
    assert client.get("/").status_code == 302
