class TestInvoicesAPI:
    def test_list_invoices_returns_200(self, client):
        resp = client.get("/api/v1/invoices/")
        assert resp.status_code == 200
        body = resp.json()
        assert body["count"] == 3
        assert len(body["data"]) == 3

    def test_list_invoices_filter_by_status(self, client):
        resp = client.get("/api/v1/invoices/", params={"status": "pending"})
        assert resp.status_code == 200
        body = resp.json()
        assert body["count"] == 1
        assert body["data"][0]["payment_status"] == "pending"

    def test_list_invoices_invalid_status(self, client):
        resp = client.get("/api/v1/invoices/", params={"status": "invalid"})
        assert resp.status_code == 422

    def test_get_invoice_by_id(self, client):
        resp = client.get("/api/v1/invoices/id-001")
        assert resp.status_code == 200
        body = resp.json()
        assert body["invoice_id"] == "id-001"
        assert body["customer_name"] == "Acme Corp"

    def test_get_invoice_not_found(self, client):
        resp = client.get("/api/v1/invoices/nonexistent")
        assert resp.status_code == 404

    def test_health_check(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200
        assert resp.json() == {"status": "ok"}
