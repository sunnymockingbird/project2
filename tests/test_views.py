import json
from datetime import date
from unittest.mock import Mock, patch

import pandas as pd
import pytest

from src import views
from src.main import get_main_page


@pytest.mark.parametrize(
    "hour, expected",
    [
        (0, "Доброй ночи"),
        (5, "Доброй ночи"),
        (6, "Доброе утро"),
        (11, "Доброе утро"),
        (12, "Добрый день"),
        (17, "Добрый день"),
        (18, "Добрый вечер"),
        (22, "Добрый вечер"),
        (23, "Доброй ночи"),
    ],
)
def test_greet(hour: int, expected: str) -> None:
    current_datetime = f"2026-11-30 {hour:02d}:00:00"
    assert views.greet(current_datetime) == expected


def test_get_info_for_cards(sample_transactions: pd.DataFrame, current_date: date) -> None:
    with patch(
        "src.views.calculate_expenses",
        side_effect=[1500.0, 2500.0],
    ) as mock_calculate:
        result = views.get_info_for_cards(sample_transactions, current_date)

    assert result == [
        {
            "last_digits": "1111",
            "total_spent": 1500.0,
            "cashback": 15.0,
        },
        {
            "last_digits": "2222",
            "total_spent": 2500.0,
            "cashback": 25.0,
        },
    ]

    assert mock_calculate.call_count == 2


def test_get_top_transactions(sample_transactions: pd.DataFrame, current_date: date) -> None:
    result = views.get_top_transactions(sample_transactions, current_date)

    assert result == [
        {
            "date": "05.11.2026",
            "amount": -1500.0,
            "category": "Супермаркеты",
            "description": "Покупка продуктов",
        },
        {
            "date": "10.11.2026",
            "amount": -2500.0,
            "category": "Рестораны",
            "description": "Оплата обеда",
        },
        {
            "date": "15.11.2026",
            "amount": 5000.0,
            "category": "Пополнения",
            "description": "Пополнение карты",
        },
    ]


def test_get_exchange_rates(current_date: date) -> None:
    settings = Mock(currencies=["USD", "EUR"])

    with (
        patch(
            "src.views.read_user_settings",
            return_value=settings,
        ),
        patch(
            "src.views.convert_in_rub",
            side_effect=[90.5, 98.2],
        ) as mock_convert,
    ):
        result = views.get_exchange_rates(current_date)

    assert result == [
        {"currency": "USD", "rate": 90.5},
        {"currency": "EUR", "rate": 98.2},
    ]

    assert mock_convert.call_count == 2


def test_get_stock_prices() -> None:
    settings = Mock(stocks=["AAPL", "AMZN"])

    with (
        patch(
            "src.views.read_user_settings",
            return_value=settings,
        ),
        patch(
            "src.views.get_stock_price",
            side_effect=[200.5, 210.3],
        ) as mock_price,
    ):
        result = views.get_stock_prices()

    assert result == [
        {"stock": "AAPL", "price": 200.5},
        {"stock": "AMZN", "price": 210.3},
    ]

    assert mock_price.call_count == 2


def test_get_main_page(sample_transactions: pd.DataFrame, current_date: date) -> None:
    with (
        patch(
            "src.views.greet",
            return_value="Доброе утро",
        ),
        patch(
            "src.views.get_info_for_cards",
            return_value=[{"last_digits": "1111"}],
        ),
        patch(
            "src.views.get_top_transactions",
            return_value=[{"amount": -1500.0}],
        ),
        patch(
            "src.views.get_exchange_rates",
            return_value=[{"currency": "USD", "rate": 90.5}],
        ),
        patch(
            "src.views.get_stock_prices",
            return_value=[{"stock": "AAPL", "price": 200.5}],
        ),
    ):

        result = get_main_page(
            sample_transactions,
            "2026-11-30 09:00:00",
        )

    result = json.loads(result)

    assert result == {
        "greeting": "Доброе утро",
        "cards": [{"last_digits": "1111"}],
        "top_transactions": [{"amount": -1500.0}],
        "currency_rates": [{"currency": "USD", "rate": 90.5}],
        "stock_prices": [{"stock": "AAPL", "price": 200.5}],
    }
