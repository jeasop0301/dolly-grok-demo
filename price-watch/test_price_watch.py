"""Unit tests for price-watch. No network."""

import io
import unittest
import urllib.error
from decimal import Decimal
from unittest import mock

import price_watch

CATALOGUE_SNIPPET = """
<article class="product_pod">
  <h3><a href="catalogue/foo_1/index.html" title="Foo">Foo</a></h3>
  <div class="product_price">
    <p class="price_color">&pound;13.46</p>
  </div>
</article>
<p>Basket £2.00</p>
"""

PRODUCT_PAGE = """
<div class="product_main">
  <h1>A Light in the Attic</h1>
  <p class="price_color">£51.77</p>
</div>
<table>
  <tr><th>Price (excl. tax)</th><td>£51.77</td></tr>
  <tr><th>Price (incl. tax)</th><td>£99.00</td></tr>
  <tr><th>Tax</th><td>£0.00</td></tr>
</table>
"""

INCL_TAX_ONLY = """
<p>Shipping £2.00</p>
<tr><th>Price (incl. tax)</th><td>£40.00</td></tr>
"""


class ExtractPriceTests(unittest.TestCase):
    def test_price_color_beats_other_amounts(self):
        self.assertEqual(price_watch.extract_price(CATALOGUE_SNIPPET), Decimal("13.46"))

    def test_product_page_prefers_badge_over_table(self):
        self.assertEqual(price_watch.extract_price(PRODUCT_PAGE), Decimal("51.77"))

    def test_itemprop_content(self):
        html = '<span itemprop="price" content="9.99">nine</span>'
        self.assertEqual(price_watch.extract_price(html), Decimal("9.99"))

    def test_incl_tax_when_no_badge(self):
        self.assertEqual(price_watch.extract_price(INCL_TAX_ONLY), Decimal("40.00"))

    def test_currency_fallback(self):
        self.assertEqual(price_watch.extract_price("<p>Now $7.50</p>"), Decimal("7.50"))

    def test_thousands_separator(self):
        html = '<p class="price_color">£1,234.50</p>'
        self.assertEqual(price_watch.extract_price(html), Decimal("1234.50"))

    def test_missing(self):
        self.assertIsNone(price_watch.extract_price("<p>no price here</p>"))
        self.assertIsNone(price_watch.extract_price(""))


class DecideTests(unittest.TestCase):
    def test_buy_when_at_or_under_target(self):
        self.assertEqual(price_watch.decide(Decimal("15.00"), Decimal("15.00")), "BUY")
        self.assertEqual(price_watch.decide(Decimal("14.99"), Decimal("15.00")), "BUY")

    def test_wait_when_over_target(self):
        self.assertEqual(price_watch.decide(Decimal("15.01"), Decimal("15.00")), "WAIT")

    def test_negative_rejected(self):
        with self.assertRaises(ValueError):
            price_watch.decide(Decimal("-1"), Decimal("15"))


class MainTests(unittest.TestCase):
    def _run(self, html, target, *, fetch_exc=None):
        stdout, stderr = io.StringIO(), io.StringIO()
        side = fetch_exc if fetch_exc is not None else None
        patcher = (
            mock.patch.object(price_watch, "fetch", side_effect=side)
            if fetch_exc is not None
            else mock.patch.object(price_watch, "fetch", return_value=html)
        )
        with patcher, mock.patch("sys.stdout", stdout), mock.patch("sys.stderr", stderr):
            code = price_watch.main(["https://example.test/book", target])
        return code, stdout.getvalue().strip(), stderr.getvalue()

    def test_buy_line(self):
        code, out, _err = self._run('<p class="price_color">£12.50</p>', "15.00")
        self.assertEqual(code, 0)
        self.assertEqual(out, "BUY 12.50")

    def test_wait_line(self):
        code, out, _err = self._run('<p class="price_color">£20.00</p>', "15")
        self.assertEqual(code, 0)
        self.assertEqual(out, "WAIT 20.00")

    def test_missing_price(self):
        code, _out, err = self._run("<html></html>", "15")
        self.assertEqual(code, 2)
        self.assertIn("no price", err)

    def test_fetch_error(self):
        code, _out, err = self._run("", "15", fetch_exc=urllib.error.URLError("down"))
        self.assertEqual(code, 1)
        self.assertIn("fetch failed", err)


if __name__ == "__main__":
    unittest.main()
