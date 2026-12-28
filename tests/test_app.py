import unittest
from datetime import datetime
from unittest.mock import patch

import app as marketplace


class Result:
    def __init__(self, *, row=None, rows=None, value=None):
        self.row = row
        self.rows = rows or []
        self.value = value

    def mappings(self):
        return self

    def one(self):
        return self.row

    def all(self):
        return self.rows

    def scalar_one(self):
        return self.value


class FakeConnection:
    def __init__(self, engine):
        self.engine = engine

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def execute(self, query, params=None):
        query_text = str(query)
        self.engine.queries.append((query_text, params or {}))
        if "COUNT(*) FILTER" in query_text:
            return Result(row={"available": 3, "new_vehicles": 2, "used_vehicles": 1})
        if "COALESCE(SUM(amount)" in query_text:
            return Result(value=1450000)
        if "FROM sale s" in query_text:
            return Result(rows=[{
                "sale_date": datetime(2026, 12, 1),
                "amount": 1450000,
                "brand": "Toyota",
                "model": "Corolla",
            }])
        return Result(rows=[{
            "vehicle_id": 8,
            "brand": "Toyota",
            "model": "Corolla",
            "year": 2020,
            "price": 1450000,
            "color": "Silver",
            "mileage": 68000,
            "condition": "used",
            "status": "available",
        }])


class FakeEngine:
    def __init__(self):
        self.queries = []

    def connect(self):
        return FakeConnection(self)


class MarketplaceRoutesTest(unittest.TestCase):
    def setUp(self):
        self.engine = FakeEngine()
        self.engine_patch = patch.object(marketplace, "engine", self.engine)
        self.engine_patch.start()
        self.addCleanup(self.engine_patch.stop)
        self.client = marketplace.app.test_client()

    def test_dashboard_renders_metrics_and_recent_sales(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Vehicles ready for sale", response.data)
        self.assertIn(b"Toyota Corolla", response.data)

    def test_inventory_search_and_filters_are_bound(self):
        response = self.client.get(
            "/vehicles?q=Toyota&status=available&condition=used"
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Toyota Corolla", response.data)
        query, params = self.engine.queries[-1]
        self.assertIn("brand ILIKE :search", query)
        self.assertIn("status = :status", query)
        self.assertIn("condition = :condition", query)
        self.assertEqual(params, {
            "search": "%Toyota%",
            "status": "available",
            "condition": "used",
        })


if __name__ == "__main__":
    unittest.main()
