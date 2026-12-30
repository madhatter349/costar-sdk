"""Sale-comps criteria builder — observed 2026-12-30 NYC probe."""

import unittest

from costar_sdk.criteria import sale_comp_criteria


class SaleCompCriteriaTest(unittest.TestCase):
    def test_default_has_no_property_block(self):
        criteria = sale_comp_criteria()
        self.assertNotIn("Property", criteria)
        self.assertEqual(criteria["ListingType"], 0)

    def test_property_types_and_condo_flags(self):
        criteria = sale_comp_criteria(
            sold_since="2026-01-01T00:00:00.000Z",
            property_types=[11],
            condos=True,
            cooperative=True,
        )
        self.assertEqual(criteria["Property"]["PropertyTypes"], [11])
        self.assertEqual(
            criteria["Property"]["Building"]["Multifamily"],
            {"Condos": 1, "Cooperative": 1},
        )

    def test_sold_date_is_minimum_only(self):
        criteria = sale_comp_criteria(sold_since="2026-01-01T00:00:00.000Z")
        sold_date = criteria["Sale"]["SaleComp"]["SoldDate"]
        self.assertEqual(sold_date, {"Minimum": "2026-01-01T00:00:00.000Z"})
        self.assertNotIn("Maximum", sold_date)

    def test_false_flags_emit_zero(self):
        criteria = sale_comp_criteria(
            property_types=[11], condos=False, cooperative=False
        )
        self.assertEqual(
            criteria["Property"]["Building"]["Multifamily"],
            {"Condos": 0, "Cooperative": 0},
        )


if __name__ == "__main__":
    unittest.main()
