from fastapi.testclient import TestClient

from app.main import app


def test_tenant_views_use_request_identity(monkeypatch, tmp_path):
    import app.main as main

    monkeypatch.setattr(main, "DB", str(tmp_path / "portal.db"))
    with TestClient(app) as client:
        with main.conn() as db:
            db.execute("INSERT INTO tickets VALUES ('own','demo','operator','order','review','open')")
            db.execute("INSERT INTO tickets VALUES ('different','other','operator','order','review','open')")
            db.execute("INSERT INTO deployments VALUES ('own','demo','crm','operator','dev','requested')")
            db.execute("INSERT INTO deployments VALUES ('different','other','crm','operator','dev','requested')")
        main.record("test", {"id": "own", "tenant": "demo"})
        main.record("test", {"id": "different", "tenant": "other"})
        assert [row["id"] for row in client.get("/api/tickets").json()] == ["own"]
        assert [row["id"] for row in client.get("/api/deployments").json()] == ["own"]
        assert len(client.get("/api/audit").json()) == 1
