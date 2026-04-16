class TestInvoiceRepository:
    def test_list_all_invoices(self, test_repository):
        results = test_repository.list_invoices()
        assert len(results) == 3

    def test_list_invoices_filter_by_status(self, test_repository):
        results = test_repository.list_invoices(status="paid")
        assert len(results) == 1
        assert results[0]["invoice_number"] == "INV-2024-0001"

    def test_list_invoices_filter_no_match(self, test_repository):
        results = test_repository.list_invoices(status="paid_late")
        assert len(results) == 0

    def test_get_by_id_found(self, test_repository):
        result = test_repository.get_by_id("id-001")
        assert result is not None
        assert result["customer_name"] == "Acme Corp"

    def test_get_by_id_not_found(self, test_repository):
        result = test_repository.get_by_id("nonexistent")
        assert result is None
