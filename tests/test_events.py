import json
from datetime import date
from unittest.mock import patch

import pandas as pd
import pytest

from src.events import get_expenses_by_category, get_incomes_by_category, get_period, get_reports


@pytest.mark.parametrize(
    "period_mode, expected_start",
    [
        ("W", date(2026, 11, 30)),
        ("M", date(2026, 11, 1)),
        ("Y", date(2026, 1, 1)),
        ("ALL", date(2026, 10, 1)),
        ("Q", date(2026, 11, 1)),
    ],
)
def test_get_period(sample_transactions: pd.DataFrame, period_mode: str, expected_start: tuple) -> None:
    result = get_period(
        "2026-11-30 09:00:00",
        sample_transactions,
        period_mode,
    )
    assert result is not None
    assert result == (expected_start, date(2026, 11, 30))


def test_get_period_empty_data(sample_transactions: pd.DataFrame) -> None:
    empty_data = sample_transactions.iloc[0:0]

    result = get_period(
        "2026-11-30 09:00:00",
        empty_data,
        "ALL",
    )
    assert result is None


def test_get_period_invalid_date(sample_transactions: pd.DataFrame) -> None:
    invalid_data = sample_transactions.copy()
    invalid_data.loc[0, "Дата операции"] = "неверная дата"

    result = get_period(
        "2026-11-30 09:00:00",
        invalid_data,
        "ALL",
    )
    assert result is None


def test_get_expenses_by_category(sample_transactions: pd.DataFrame) -> None:
    data = sample_transactions.copy()
    data.loc[0, "Категория"] = "Переводы"
    data.loc[1, "Категория"] = "Наличные"

    main_categories, transfers_and_cash = get_expenses_by_category(data)

    assert main_categories == [
        {"category": "Супермаркеты", "amount": 3000.0},
    ]
    assert transfers_and_cash == [
        {"category": "Наличные", "amount": 2500.0},
        {"category": "Переводы", "amount": 1500.0},
    ]


def test_get_incomes_by_category(sample_transactions: pd.DataFrame) -> None:
    result = get_incomes_by_category(sample_transactions)

    assert result == [
        {"category": "Пополнения", "amount": 5000.0},
    ]


def test_get_reports(sample_transactions: pd.DataFrame) -> None:
    with (
        patch(
            "src.reports.get_exchange_rates",
            return_value={"USD": 80.0, "EUR": 90.0},
        ),
        patch(
            "src.reports.get_stock_prices",
            return_value={"AAPL": 250.0},
        ),
    ):
        result = get_reports(
            sample_transactions,
            "2026-11-30 00:00:00",
            "M",
        )

    report = json.loads(result)

    assert report["expenses"]["total_amount"] == 4000
    assert report["expenses"]["main"] == [
        {"category": "Рестораны", "amount": 2500},
        {"category": "Супермаркеты", "amount": 1500},
    ]
    assert report["income"]["total_amount"] == 5000
    assert report["income"]["main"] == [
        {"category": "Пополнения", "amount": 5000},
    ]
    assert report["currency_rates"] == {"USD": 80.0, "EUR": 90.0}
    assert report["stock_prices"] == {"AAPL": 250.0}
