from decimal import Decimal

import pytest

from apps.orders.services import calculate_financials


@pytest.mark.parametrize(
    "subtotal,rate,expected_commission",
    [(5000, Decimal("0.15"), 750)],
)
def test_calculate_financials(subtotal, rate, expected_commission):
    result = calculate_financials(subtotal=subtotal, commission_rate=rate)
    assert result["commission_amount"] == expected_commission
    assert result["vendor_payout"] == subtotal - expected_commission
    assert result["total_amount"] == subtotal + result["delivery_fee"]
