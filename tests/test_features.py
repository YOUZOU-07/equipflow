import pytest

from app import db
from app.models import Equipment, Ticket, User

NEW = {"name": "Scanner", "category": "Informatique", "serial_number": "SC-1",
       "location": "B2", "status": "available"}


@pytest.mark.parametrize("role", ["admin", "technician", "user"])
def test_pages_render(client, login, role):
    login(role)
    for url in ("/", "/equipment/", "/reservations/", "/tickets/", "/api/equipment"):
        assert client.get(url).status_code == 200


@pytest.mark.parametrize("url", ["/users/", "/equipment/new"])
def test_admin_only(client, login, url):
    login("user")
    assert client.get(url).status_code == 403


def test_equipment_crud(client, login):
    login("admin")
    client.post("/equipment/new", data=NEW)
    item = db.session.query(Equipment).filter_by(serial_number="SC-1").one()
    client.post(f"/equipment/{item.id}/edit", data={**NEW, "location": "C3"})
    assert db.session.get(Equipment, item.id).location == "C3"
    page = client.post("/equipment/new", data=NEW).get_data(as_text=True)
    assert "existe déjà" in page
    client.post(f"/equipment/{item.id}/delete")
    assert db.session.get(Equipment, item.id) is None
    client.post("/equipment/1/delete")  # a un historique / has history
    assert db.session.get(Equipment, 1).status == "retired"
    assert client.get("/equipment/999/edit").status_code == 404
    assert client.get("/equipment/?q=camé").status_code == 200


def test_ticket_workflow(client, login):
    login("user")
    client.post("/tickets/", data={"equipment_id": 2, "title": "Écran", "description": "Noir", "priority": "low"})
    ticket = db.session.query(Ticket).filter_by(title="Écran").one()
    assert client.post(f"/tickets/{ticket.id}/update", data={"status": "resolved"}).status_code == 403
    client.post("/logout")
    login("technician")
    client.post(f"/tickets/{ticket.id}/update", data={"status": "in_progress"})
    assert db.session.get(Equipment, 2).status == "maintenance"
    client.post(f"/tickets/{ticket.id}/update", data={"status": "resolved", "intervention": "Câble"})
    assert db.session.get(Equipment, 2).status == "available"
    assert db.session.get(Ticket, ticket.id).resolved_at is not None
    assert client.get("/api/kpis").json["tickets_by_status"]["resolved"] == 1


def test_change_role(client, login):
    login("admin")
    target = db.session.query(User).filter_by(role="user").one()
    client.post(f"/users/{target.id}/role", data={"role": "technician"})
    assert db.session.get(User, target.id).role == "technician"
    assert client.get("/users/").status_code == 200


def test_public_endpoints_and_seed(app, client, monkeypatch):
    assert client.get("/health").json == {"status": "ok"}
    assert client.get("/api/docs/").status_code == 200
    monkeypatch.setenv("SEED_PASSWORD", "anything-long")
    assert "déjà" in app.test_cli_runner().invoke(args=["seed"]).output


def test_secret_key_mandatory(monkeypatch):
    from app import create_app

    monkeypatch.delenv("SECRET_KEY", raising=False)
    with pytest.raises(RuntimeError):
        create_app()
