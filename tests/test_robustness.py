"""Regression tests for inputs whose scale or length used to break the calculation."""
import importlib.util
import math
import tempfile
import unittest
from pathlib import Path

from finmodel import DCFModel, OpeningBalance
from finmodel.validation.balance_checks import circular_references

HAS_QUANT = all(importlib.util.find_spec(name) for name in ("numpy", "scipy"))
HAS_EXCEL = importlib.util.find_spec("openpyxl") is not None


def model(revenue=1e8, **kwargs):
    return DCFModel(revenue=revenue, ebitda_margin=.223, revenue_growth=.0371, **kwargs).forecast(years=10)


class ModelTests(unittest.TestCase):
    def test_audit_ignores_rounding_at_any_currency_scale(self):
        for revenue in (1e8, 1e11, 4.5e13):
            with self.subTest(revenue=revenue):
                self.assertEqual([f for f in model(revenue).audit() if f.severity == "error"], [])

    def test_audit_still_reports_a_real_shortfall_in_a_large_model(self):
        broke = DCFModel(revenue=1e11, ebitda_margin=.01, opening=OpeningBalance(debt=1e10),
                         annual_debt_repayment=1e9).forecast()
        self.assertIn("NEGATIVE_CASH", {f.code for f in broke.audit()})

    def test_default_sensitivity_moves_revenue_by_ten_percent(self):
        grid = model(100.0).sensitivity("revenue", "wacc")
        self.assertEqual(sorted({round(row, 6) for row, _ in grid}), [90, 100, 110])

    def test_circular_references(self):
        self.assertEqual(circular_references({"a": ["b"], "b": ["c"], "c": ["a"]}), [("a", "b", "c", "a")])
        self.assertEqual(circular_references({"a": ["a"]}), [("a", "a")])
        self.assertEqual(circular_references({"a": ["b", "c"], "b": ["d"], "c": ["d"]}), [])
        self.assertEqual(circular_references({i: [i + 1] for i in range(5000)}), [])


@unittest.skipUnless(HAS_EXCEL, "openpyxl not installed")
class ExcelTests(unittest.TestCase):
    def test_foreign_workbook_is_explained(self):
        from openpyxl import Workbook
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "other.xlsx"
            Workbook().save(path)
            with self.assertRaisesRegex(ValueError, "missing sheets: Assumptions, Opening"):
                DCFModel.from_excel(path)

    def test_name_may_start_with_equals_but_inputs_may_not(self):
        from openpyxl import load_workbook
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "model.xlsx"
            original = model(name="=Base")
            original.export_excel(path)
            loaded = DCFModel.from_excel(path)
            self.assertEqual(loaded.name, "=Base")
            self.assertAlmostEqual(loaded.enterprise_value(), original.enterprise_value())
            book = load_workbook(path)
            book["Opening"]["B1"] = "=1+1"
            book.save(path)
            with self.assertRaisesRegex(ValueError, "formulas"):
                DCFModel.from_excel(path)


@unittest.skipUnless(HAS_QUANT, "numpy and scipy not installed")
class QuantTests(unittest.TestCase):
    def test_bond_yield_round_trips_for_long_bonds(self):
        from finmodel.fixed_income.bonds import bond_analytics, bond_yield
        for years, frequency in ((1, 1), (30, 2), (30, 12), (100, 2), (100, 12)):
            for expected in (-.01, 0, .05, .4):
                with self.subTest(years=years, frequency=frequency, expected=expected):
                    price = bond_analytics(100, .05, years, expected, frequency).price
                    self.assertAlmostEqual(bond_yield(price, 100, .05, years, frequency), expected, places=9)

    def test_minimum_variance_does_not_depend_on_units(self):
        import numpy as np
        from finmodel.portfolio.optimization import minimum_variance
        cov = np.array([[.04, .006, .002], [.006, .09, .01], [.002, .01, .16]])
        exact = np.linalg.solve(cov, np.ones(3))
        exact /= exact.sum()
        for scale in (1e4, 1, 1 / 252, 1e-6, 1e-10):
            with self.subTest(scale=scale):
                np.testing.assert_allclose(minimum_variance([.05, .06, .07], cov * scale).weights, exact, atol=1e-5)

    def test_target_return_holds_for_small_returns(self):
        import numpy as np
        from finmodel.portfolio.optimization import minimum_variance
        mu = np.array([1e-5, 2e-5, 5e-5])
        result = minimum_variance(mu, np.diag([1e-6, 2e-6, 9e-6]), target_return=4e-5)
        self.assertGreaterEqual(result.weights @ mu, 4e-5 - 1e-11)

    def test_constant_returns_have_no_sharpe(self):
        from finmodel.analysis.returns import performance, simple_returns
        from finmodel.research.validation import probabilistic_sharpe
        for returns in ([.001] * 250, simple_returns([100 * 1.001 ** t for t in range(250)])):
            result = performance(returns)
            self.assertEqual(result.annualized_volatility, 0)
            self.assertIsNone(result.sharpe)
            with self.assertRaises(ValueError):
                probabilistic_sharpe(returns)
        self.assertTrue(math.isfinite(performance([.001, .0011] * 50).sharpe))

    def test_indefinite_covariance_is_rejected_at_any_scale(self):
        import numpy as np
        from finmodel.analysis._inputs import covariance
        for scale in (1, 1e-6, 1e-12):
            with self.assertRaises(ValueError):
                covariance(np.array([[1, 2], [2, 1.]]) * scale)
            covariance(np.array([[1, 1], [1, 1.]]) * scale)  # singular but valid


if __name__ == "__main__":
    unittest.main()
