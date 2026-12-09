import json
from unittest.mock import patch

from src import main as main_module


def test_get_main_page(sample_transactions, current_date):
    current_datetime = f"{current_date:%Y-%m-%d} 23:59:59"
    with (
        patch("src.main.greet", return_value="Добрый вечер") as mock_greet,
        patch("src.main.get_info_for_cards", return_value=[{"card": "1111"}]) as mock_cards,
        patch("src.main.get_top_transactions", return_value=[{"amount": -1500}]),
        patch("src.main.get_exchange_rates", return_value=[{"currency": "USD"}]),
        patch("src.main.get_stock_prices", return_value=[{"stock": "AAPL"}]),
    ):
        result = main_module.get_main_page(sample_transactions, current_datetime)
    result_dict = json.loads(result)

    assert result_dict["greeting"] == "Добрый вечер"
    assert result_dict["cards"] == [{"card": "1111"}]
    assert result_dict["top_transactions"] == [{"amount": -1500}]
    assert result_dict["currency_rates"] == [{"currency": "USD"}]
    assert result_dict["stock_prices"] == [{"stock": "AAPL"}]

    mock_greet.assert_called_once_with(current_datetime)
    mock_cards.assert_called_once_with(sample_transactions, current_date)


def test_main(sample_transactions):
    current_datetime = "2026-11-30 23:59:59"
    with (
        patch("builtins.input", return_value=current_datetime),
        patch("src.main.read_file", return_value=sample_transactions) as mock_read_file,
        patch("src.main.get_main_page", return_value='{"result": "ok"}') as mock_get_main_page,
        patch("builtins.print") as mock_print,
    ):
        main_module.main()
    mock_read_file.assert_called_once_with(str(main_module.BASE_DIR / "data" / "Operations.xlsx"))
    mock_get_main_page.assert_called_once_with(sample_transactions, current_datetime)
    mock_print.assert_called_once_with('{"result": "ok"}')


def test_view_events(sample_transactions):
    current_datetime = "2026-11-30 23:59:59"
    with patch("src.main.get_reports", return_value="Отчёт") as mock_get_reports:
        result = main_module.view_events(sample_transactions, current_datetime)

    assert result == "Отчёт"
    mock_get_reports.assert_called_once_with(sample_transactions, current_datetime, "M")


def test_view_services(sample_transactions):
    with patch(
        "src.main.analyze_cashback_categories",
        return_value={"Супермаркеты": 150},
    ) as mock_service:
        result = main_module.view_services(
            sample_transactions,
            "Анализ категорий кэшбэка",
            2026,
            11,
            "2026-11-30 23:59:59",
        )

    assert result == {"Супермаркеты": 150}
    mock_service.assert_called_once_with(sample_transactions, 2026, 11)


def test_view_reports(sample_transactions):
    current_datetime = "2026-11-30 23:59:59"
    with (
        patch("src.main.spending_by_category", return_value="По категории") as mock_category,
        patch("src.main.spending_by_weekday", return_value="По дням недели") as mock_weekday,
        patch("src.main.spending_by_workday", return_value="По рабочим дням") as mock_workday,
    ):
        result = main_module.view_reports(sample_transactions, "Супермаркеты", current_datetime)

    assert result == {
        "spending_by_category": "По категории",
        "spending_by_weekday": "По дням недели",
        "spending_by_workday": "По рабочим дням",
    }

    mock_category.assert_called_once_with(sample_transactions, "Супермаркеты", optional_date=current_datetime)
    mock_weekday.assert_called_once_with(sample_transactions, optional_date=current_datetime)
    mock_workday.assert_called_once_with(sample_transactions, optional_date=current_datetime)
