import json

import pandas as pd

from src.services import (
    analyze_cashback_categories,
    get_dicts_for_investment,
    investment_bank,
    search_phone_numbers,
    search_transactions_p2p,
    simple_search,
)


def test_analyze_cashback_categories() -> None:
    data = pd.DataFrame(
        {
            "Дата операции": [
                "31.01.2026 10:00:00",
                "01.02.2026 10:00:00",
                "15.02.2026 12:00:00",
                "28.02.2026 15:00:00",
                "01.03.2026 10:00:00",
            ],
            "Категория": [
                "Аптеки",
                "Супермаркеты",
                "Супермаркеты",
                None,
                "Аптеки",
            ],
            "Кэшбэк": [100, 50, 70, 30, 200],
        }
    )

    result = analyze_cashback_categories(data, 2026, 2)

    assert json.loads(result) == {
        "Супермаркеты": 120,
    }


def test_get_dicts_for_investment() -> None:
    data = pd.DataFrame(
        {
            "Дата операции": [
                "05.11.2026 10:30:00",
                "06.11.2026 12:00:00",
                "07.11.2026 15:45:00",
            ],
            "Сумма операции": [-1712, -50, -100],
            "Валюта операции": ["RUB", "USD", "EUR"],
        }
    )
    result = get_dicts_for_investment(data)
    assert result == [{"Дата операции": "2026-11-05", "Сумма операции": -1712}]


def test_get_dicts_for_investment_without_rub() -> None:
    data = pd.DataFrame(
        {
            "Дата операции": ["05.11.2026 10:30:00"],
            "Сумма операции": [-100],
            "Валюта операции": ["USD"],
        }
    )
    result = get_dicts_for_investment(data)
    assert result == []


def test_investment_bank() -> None:
    transactions = [
        {"Дата операции": "2026-11-05", "Сумма операции": -1712},
        {"Дата операции": "2026-11-10", "Сумма операции": -50},
        {"Дата операции": "2026-11-15", "Сумма операции": -100},
        {"Дата операции": "2026-10-20", "Сумма операции": -75},
        {"Дата операции": "2026-11-20", "Сумма операции": 500},
    ]
    result = investment_bank("2026-11", transactions, 50)
    assert result == 38


def test_simple_search() -> None:
    data = pd.DataFrame(
        {
            "Дата операции": [
                "05.11.2026 10:00:00",
                "06.11.2026 12:00:00",
                "07.11.2026 15:00:00",
            ],
            "Категория": ["Супермаркеты", "Переводы", "Аптеки"],
            "Описание": ["Пятёрочка", "Валерий А.", "Магнит"],
            "Сумма платежа": [-1500, -2000, -800],
        }
    )
    result = json.loads(simple_search(data, "сУпЕр", "2026-11-08 10:00:00"))
    assert len(result) == 1
    assert result[0]["Описание"] == "Пятёрочка"


def test_simple_search_no_matches() -> None:
    data = pd.DataFrame(
        {
            "Дата операции": ["05.11.2026 10:00:00"],
            "Категория": ["Супермаркеты"],
            "Описание": ["Пятёрочка"],
        }
    )
    result = simple_search(data, "Аптеки", "2026-11-08 10:00:00")
    assert result == "[]"


def test_search_phone_numbers() -> None:
    data = pd.DataFrame(
        {
            "Дата операции": [
                "05.11.2026 10:00:00",
                "06.11.2026 12:00:00",
                "09.11.2026 15:00:00",
            ],
            "Категория": ["Мобильная связь", "Мобильная связь", "Мобильная связь"],
            "Описание": [
                "МТС +7 921 111-22-33",
                "Тинькофф Мобайл +7 995 555-55-55",
                "МТС +7 921 444-55-66",
            ],
            "Сумма платежа": [-500, -700, -300],
        }
    )
    result = json.loads(search_phone_numbers(data, "2026-11-08 10:00:00"))
    assert len(result) == 2
    assert result[0]["Описание"] == "МТС +7 921 111-22-33"
    assert result[1]["Описание"] == "Тинькофф Мобайл +7 995 555-55-55"


def test_search_phone_numbers_no_matches() -> None:
    data = pd.DataFrame(
        {
            "Дата операции": ["05.11.2026 10:00:00"],
            "Категория": ["Переводы"],
            "Описание": ["Валерий А."],
        }
    )
    result = search_phone_numbers(data, "2026-11-08 10:00:00")
    assert result == "[]"


def test_search_transactions_p2p() -> None:
    data = pd.DataFrame(
        {
            "Дата операции": [
                "05.11.2026 10:00:00",
                "06.11.2026 12:00:00",
                "07.11.2026 15:00:00",
                "09.11.2026 15:00:00",
            ],
            "Категория": [
                "Переводы",
                "Переводы",
                "Супермаркеты",
                "Переводы",
            ],
            "Описание": [
                "Перевод Валерий А.",
                "Перевод Сергей З.",
                "Перевод Артем П.",
                "Перевод Иван К.",
            ],
            "Сумма платежа": [-1000, -2000, -500, -3000],
        }
    )
    result = json.loads(search_transactions_p2p(data, "2026-11-08 10:00:00"))
    assert len(result) == 2
    assert result[0]["Описание"] == "Перевод Валерий А."
    assert result[1]["Описание"] == "Перевод Сергей З."


def test_search_transactions_p2p_no_matches() -> None:
    data = pd.DataFrame(
        {
            "Дата операции": ["05.11.2026 10:00:00"],
            "Категория": ["Супермаркеты"],
            "Описание": ["Пятёрочка"],
        }
    )
    result = search_transactions_p2p(data, "2026-11-08 10:00:00")
    assert result == "[]"
