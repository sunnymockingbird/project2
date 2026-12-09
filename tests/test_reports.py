from unittest.mock import patch

import pandas as pd
import pytest

from src.reports import save_report, spending_by_category, spending_by_weekday, spending_by_workday


def get_report_date(current_date):
    return f"{current_date:%Y-%m-%d} 23:59:59"


def test_save_report_default_filename():
    with patch("pandas.DataFrame.to_json") as mock_to_json:

        @save_report
        def test_report():
            return pd.DataFrame({"Категория": ["Продукты"], "Сумма": [-1500]})

        result = test_report()
        mock_to_json.assert_called_once_with(
            "test_report.json",
            orient="records",
            force_ascii=False,
            indent=4,
        )
        assert isinstance(result, pd.DataFrame)


def test_save_report_custom_filename():
    with patch("pandas.DataFrame.to_json") as mock_to_json:

        @save_report(filename="custom_report.json")
        def test_report():
            return pd.DataFrame({"Сумма": [-2500]})

        result = test_report()
        mock_to_json.assert_called_once_with(
            "custom_report.json",
            orient="records",
            force_ascii=False,
            indent=4,
        )
        assert result["Сумма"].tolist() == [-2500]


def test_save_report_without_arguments():
    with patch("pandas.DataFrame.to_json") as mock_to_json:

        @save_report()
        def test_report():
            return pd.DataFrame({"Сумма": [-3000]})

        result = test_report()

        mock_to_json.assert_called_once_with(
            "test_report.json",
            orient="records",
            force_ascii=False,
            indent=4,
        )
        assert result["Сумма"].tolist() == [-3000]


def test_spending_by_category(sample_transactions, current_date):
    with patch("pandas.DataFrame.to_json") as mock_to_json:
        result = spending_by_category(
            sample_transactions,
            "супермаркеты",
            get_report_date(current_date),
        )

    assert len(result) == 2
    assert result["Категория"].tolist() == [
        "Супермаркеты",
        "Супермаркеты",
    ]
    assert result["Сумма операции"].tolist() == [-1500.0, -3000.0]

    mock_to_json.assert_called_once_with(
        "spending_by_category.json",
        orient="records",
        force_ascii=False,
        indent=4,
    )

    assert isinstance(sample_transactions["Дата операции"].iloc[0], str)


def test_spending_by_weekday(sample_transactions, current_date):
    with (
        patch("pandas.DataFrame.to_json") as mock_to_json,
        patch("src.reports.convert_in_rub") as mock_convert,
    ):
        mock_convert.side_effect = lambda amount, currency, operation_date: float(amount)

        result = spending_by_weekday(
            sample_transactions,
            get_report_date(current_date),
        )

    actual = dict(zip(result["День недели"], result["Сумма в рублях"]))

    expected = {
        "Thursday": -2250.0,
        "Tuesday": -2500.0,
    }

    assert actual == expected
    mock_to_json.assert_called_once_with(
        "spending_by_weekday.json",
        orient="records",
        force_ascii=False,
        indent=4,
    )


def test_spending_by_workday(sample_transactions, current_date):
    transactions = sample_transactions.copy()
    transactions.loc[2, "Сумма операции"] = -5000.0

    with (
        patch("pandas.DataFrame.to_json") as mock_to_json,
        patch("src.reports.convert_in_rub") as mock_convert,
    ):
        mock_convert.side_effect = lambda amount, currency, operation_date: float(amount)

        result = spending_by_workday(
            transactions,
            get_report_date(current_date),
        )

    actual = dict(zip(result["День недели"], result["Сумма в рублях"]))

    expected = {
        "Рабочий": pytest.approx(-7000 / 3),
        "Выходной": -5000.0,
    }

    assert actual == expected
    mock_to_json.assert_called_once_with(
        "spending_by_workday.json",
        orient="records",
        force_ascii=False,
        indent=4,
    )
