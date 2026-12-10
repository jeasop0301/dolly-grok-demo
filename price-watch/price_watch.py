#!/usr/bin/env python3
"""Fetch a product page, extract its price, print BUY or WAIT.

BUY means the extracted price is at or below the target. Stdlib only.
"""

from __future__ import annotations

import argparse
import re
import sys
import urllib.error
import urllib.request
from decimal import Decimal, InvalidOperation

_CURRENCY = r"(?:£|\$|€|¥|₩|GBP|USD|EUR)"
_AMOUNT = r"([0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.([0-9]{1,2}))?"
_PRICE_COLOR = re.compile(
    rf"""class=["'][^"']*price_color[^"']*["'][^>]*>\s*{_CURRENCY}?\s*{_AMOUNT}""",
    re.IGNORECASE,
)
_ITEMPROP = re.compile(
    rf"""itemprop=["']price["'][^>]*content=["']{_CURRENCY}?\s*{_AMOUNT}["']""",
    re.IGNORECASE,
)
_INCL_TAX = re.compile(
    rf"""Price\s*\(incl\.\s*tax\)</th>\s*<td[^>]*>\s*{_CURRENCY}?\s*{_AMOUNT}""",
    re.IGNORECASE,
)
_CURRENCY_AMOUNT = re.compile(
    rf"""{_CURRENCY}\s*{_AMOUNT}""",
    re.IGNORECASE,
)
_PATTERNS = (_PRICE_COLOR, _ITEMPROP, _INCL_TAX, _CURRENCY_AMOUNT)
_ENTITIES = (
    ("&pound;", "£"),
    ("&#163;", "£"),
    ("&#xa3;", "£"),
    ("&#xA3;", "£"),
    ("&euro;", "€"),
    ("&#8364;", "€"),
    ("&dollar;", "$"),
    ("&#36;", "$"),
)


def _normalize(html: str) -> str:
    for entity, char in _ENTITIES:
        html = html.replace(entity, char)
    return html


def _parse_match(match: re.Match[str]) -> Decimal:
    whole = match.group(1).replace(",", "")
    frac = match.group(2)
    return Decimal(f"{whole}.{frac}" if frac else whole)


def extract_price(html: str) -> Decimal | None:
    """Return the product price, preferring a price badge over stray amounts."""
    if not html:
        return None
    text = _normalize(html)
    for pattern in _PATTERNS:
        match = pattern.search(text)
        if match:
            return _parse_match(match)
    return None


def decide(current: Decimal, target: Decimal) -> str:
    if current < 0 or target < 0:
        raise ValueError("prices must be non-negative")
    return "BUY" if current <= target else "WAIT"


def fetch(url: str, timeout: float = 30.0) -> str:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "price-watch/1.0"},
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        raw = response.read()
        charset = response.headers.get_content_charset() or "utf-8"
    return raw.decode(charset, errors="replace")


def watch(url: str, target: Decimal, *, fetch_fn=None) -> tuple[Decimal, str]:
    html = (fetch if fetch_fn is None else fetch_fn)(url)
    price = extract_price(html)
    if price is None:
        raise LookupError(f"no price found in {url}")
    return price, decide(price, target)


def _target_price(value: str) -> Decimal:
    try:
        price = Decimal(value)
    except InvalidOperation as exc:
        raise argparse.ArgumentTypeError(f"not a price: {value}") from exc
    if price < 0:
        raise argparse.ArgumentTypeError("target price must be non-negative")
    return price


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="price-watch",
        description="Fetch a product page and print BUY or WAIT against a target price.",
    )
    parser.add_argument("url", help="Product page URL")
    parser.add_argument("target", type=_target_price, help="Target price (number)")
    args = parser.parse_args(argv)
    try:
        price, decision = watch(args.url, args.target)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        print(f"fetch failed: {exc}", file=sys.stderr)
        return 1
    except LookupError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(f"{decision} {price:.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
