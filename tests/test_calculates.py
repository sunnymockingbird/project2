from datetime import date
from unittest.mock import patch

import pandas as pd
import pytest

from src.calculates import calculate_amount


@pytest.mark.parametrize(
    "operation_expense, expected",
    [
        (True, 4000.0),
        (False, 5000.0),
    ],
)
def test_calculate_rub(sample_transactions: pd.DataFrame, operation_expense: bool, expected: float) -> None:
    """Проверка расчёта расходов и поступлений в рублях."""
    result = calculate_amount(
        sample_transactions,
        date(2026, 11, 1),
        date(2026, 11, 30),
        operation_expense=operation_expense,
    )

    assert result == expected


@pytest.mark.parametrize(
    "operation_expense, expected",
    [
        (True, 1500.0),
        (False, 5000.0),
    ],
)
def test_calculate_by_card(sample_transactions: pd.DataFrame, operation_expense: bool, expected: float) -> None:
    """Проверка расчёта расходов и поступлений по конкретной карте."""
    result = calculate_amount(
        sample_transactions,
        date(2026, 11, 1),
        date(2026, 11, 30),
        card="****1111",
        operation_expense=operation_expense,
    )

    assert result == expected


def test_calculate_operation_currency_rub(sample_transactions: pd.DataFrame) -> None:
    """Проверка расчёта расходов, когда валюта платежа — RUB."""
    with patch("src.calculates.convert_in_rub") as mock_convert:
        result = calculate_amount(
            sample_transactions,
            date(2026, 11, 1),
            date(2026, 11, 30),
            card="****2222",
        )
    assert result == 2500.0
    mock_convert.assert_not_called()


@pytest.mark.parametrize(
    "operation_expense, expected",
    [
        (True, 4600.0),
        (False, 0.0),
    ],
)
def test_calculate_foreign_currency(
    sample_transactions: pd.DataFrame,
    operation_expense: bool,
    expected: float,
) -> None:
    """Проверка конвертации иностранной валюты для расходов и поступлений."""
    foreign_transaction = sample_transactions.iloc[[0]].copy()

    foreign_transaction.loc[:, "Дата операции"] = "25.11.2026 12:00:00"
    foreign_transaction.loc[:, "Дата платежа"] = "25.11.2026 12:00:00"
    foreign_transaction.loc[:, "Сумма операции"] = -50.0
    foreign_transaction.loc[:, "Валюта операции"] = "USD"
    foreign_transaction.loc[:, "Сумма платежа"] = -50.0
    foreign_transaction.loc[:, "Валюта платежа"] = "USD"

    transactions = pd.concat(
        [sample_transactions, foreign_transaction],
        ignore_index=True,
    )

    with patch(
        "src.calculates.convert_in_rub",
        return_value=-4600.0,
    ) as mock_convert:
        result = calculate_amount(
            transactions,
            date(2026, 11, 25),
            date(2026, 11, 25),
            card="****1111",
            operation_expense=operation_expense,
        )

    assert result == expected
    mock_convert.assert_called_once_with(
        -50.0,
        "USD",
        pd.Timestamp("2026-11-25 12:00:00"),
    )


def test_calculate_date_boundaries(sample_transactions: pd.DataFrame) -> None:
    """Проверка включения операций на граничных датах."""
    result = calculate_amount(
        sample_transactions,
        date(2026, 11, 5),
        date(2026, 11, 5),
    )
    assert result == 1500.0


def test_calculate_no_transactions(sample_transactions: pd.DataFrame) -> None:
    """Проверка результата при отсутствии операций за период."""
    result = calculate_amount(
        sample_transactions,
        date(2026, 9, 1),
        date(2026, 9, 30),
    )
    assert result == 0.0
