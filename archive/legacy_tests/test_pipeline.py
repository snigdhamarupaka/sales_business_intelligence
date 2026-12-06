import unittest

from src.analysis import load_sources, prepare_fact, summarize


class SalesPipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables = load_sources()
        cls.fact = prepare_fact(cls.tables)

    def test_fact_join_preserves_every_order_line(self):
        self.assertEqual(len(self.fact), len(self.tables["order_details"]))
        self.assertTrue(self.fact["order_detail_id"].is_unique)

    def test_realized_sales_exclude_returned_and_cancelled(self):
        summary = summarize(self.fact, self.tables)
        completed = self.fact[self.fact["status"] == "Completed"]
        self.assertAlmostEqual(summary["revenue"], completed["net_revenue"].sum())
        self.assertEqual(summary["completed_orders"], completed["order_id"].nunique())
        self.assertEqual(
            summary["returned_orders"],
            int((self.tables["orders"]["status"] == "Returned").sum()),
        )

    def test_customer_activity_is_not_uniform(self):
        orders_per_customer = self.fact.loc[self.fact["status"] == "Completed"].groupby("customer_id")["order_id"].nunique()
        self.assertLess(orders_per_customer.size, len(self.tables["customers"]))
        self.assertTrue(orders_per_customer.eq(1).any())
        self.assertTrue(orders_per_customer.ge(2).any())

    def test_invalid_discount_fails_validation(self):
        damaged = {name: frame.copy() for name, frame in self.tables.items()}
        damaged["order_details"].loc[0, "discount_pct"] = 1.5
        with self.assertRaisesRegex(ValueError, "discount"):
            prepare_fact(damaged)


if __name__ == "__main__":
    unittest.main()
