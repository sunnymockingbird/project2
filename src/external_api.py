import os
from datetime import date

import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("API_KEY", "")


def convert_in_rub(amount: int | float, currency: str, operation_date: pd.Timestamp | date) -> float:
    """Осуществляет конвертацию суммы в рубли"""

    if currency is None or amount is None:
        raise ValueError("Валюта/Сумма транзакции не найдена")
    if operation_date is None:
        raise ValueError("Не определена дата для конвертации валюты")

    if currency != "RUB":
        op_date_str = operation_date.strftime("%Y-%m-%d")

        url = (
            f"https://api.apilayer.com/exchangerates_data/convert?"
            f"to=RUB&from={currency}&amount={amount}&date={op_date_str}"
        )
        headers = {"apikey": API_KEY}

        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        result = response.json()

        if result.get("success") is True and "result" in result:
            return round(float(result["result"]), 2)

        raise ValueError("API не вернул результат конвертации")
    return round(float(amount), 2)


def get_stock_price(name_stock: str) -> float:
    """Возвращает последнюю цену закрытия акции"""
    if not name_stock:
        raise ValueError("Наименование акции не определено")
    url = "https://api.marketstack.com/v2/eod"

    params: dict[str, str | int] = {
        "access_key": API_KEY,
        "symbols": name_stock,
        "sort": "DESC",
        "limit": 1,
    }

    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()

    result = response.json()
    stock_data = result.get("data")

    if stock_data:
        return round(float(stock_data[0]["close"]), 2)

    raise ValueError("API не вернул данные об акции")
