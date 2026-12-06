import json
import time
from datetime import date, timedelta

import pandas as pd

from src.calculates import calculate_expenses
from src.external_api import convert_in_rub, get_stock_price
from src.utils import read_user_settings

CARD_NUM = "Номер карты"
DATE_O = "Дата операции"
AMOUNT_P = "Сумма платежа"
CATEGORY = "Категория"
DESCRIPTION = "Описание"


def greet(current_datetime: str) -> str:
    """Возвращает приветственную надпись в зависимости от времени суток"""
    greeting_words = {
        (6, 12): "Доброе утро",
        (12, 18): "Добрый день",
        (18, 23): "Добрый вечер",
        (0, 6): "Доброй ночи",
        (23, 24): "Доброй ночи",
    }
    hour = time.strptime(current_datetime, "%Y-%m-%d %H:%M:%S").tm_hour
    for hours, greet_word in greeting_words.items():
        if hour in range(*hours):
            return greet_word
    raise AssertionError


def get_info_for_cards(data: pd.DataFrame, end_date: date) -> list[dict]:
    """Возвращает информацию о картах: последние 4 цифры номера, общие траты по карте, сумму кэшбэка"""
    cards_list = data[CARD_NUM].dropna().unique()
    start_date = end_date.replace(day=1)
    cards_info = []
    for card in cards_list:
        card_mask = "".join([el for el in card if el.isdigit()])
        card_expenses = calculate_expenses(data, start_date, end_date, card)
        cash_back = round(card_expenses / 100, 2)
        card_dict = {"last_digits": card_mask, "total_spent": card_expenses, "cashback": cash_back}
        cards_info.append(card_dict)
    return cards_info


def get_top_transactions(data: pd.DataFrame, end_date: date) -> list[dict]:
    """Возвращает пять самых больших транзакций"""
    data = data.copy()
    start_date = end_date.replace(day=1)

    pattern = "%d.%m.%Y %H:%M:%S"
    data[DATE_O] = pd.to_datetime(data[DATE_O], format=pattern)

    data = data.loc[
        (data[DATE_O] >= pd.Timestamp(start_date)) & (data[DATE_O] < pd.Timestamp(end_date + timedelta(days=1)))
    ]

    data["abs_amount"] = data[AMOUNT_P].abs()
    top_indices = data.nlargest(5, "abs_amount").index

    top_transactions = data.loc[top_indices].sort_index()

    return [
        {
            "date": row[DATE_O].strftime("%d.%m.%Y"),
            "amount": row[AMOUNT_P],
            "category": row[CATEGORY],
            "description": row[DESCRIPTION],
        }
        for _, row in top_transactions.iterrows()
    ]


def get_exchange_rates(current_date: date) -> list[dict[str, str | float]]:
    """Возвращает курсы валют"""
    currencies = read_user_settings().currencies
    currency_rates = []
    for currency in currencies:
        rate = convert_in_rub(1, currency, current_date)
        currency_rates.append({"currency": currency, "rate": rate})
    return currency_rates


def get_stock_prices() -> list[dict[str, str | float]]:
    """Возвращает стоимость акций"""
    stocks = read_user_settings().stocks
    stocks_info = []
    for stock in stocks:
        price = get_stock_price(stock)
        stocks_info.append({"stock": stock, "price": price})
    return stocks_info


def get_main_page(data: pd.DataFrame, current_datetime: str) -> str:
    """Формирует и возвращает JSON с данными для главной страницы"""
    greeting = greet(current_datetime)
    current_date = date.strptime(current_datetime, "%Y-%m-%d %H:%M:%S")
    info_cards = get_info_for_cards(data, current_date)
    top_transactions = get_top_transactions(data, current_date)
    exchange_rates = get_exchange_rates(current_date)
    stock_prices = get_stock_prices()
    big_data = {
        "greeting": greeting,
        "cards": info_cards,
        "top_transactions": top_transactions,
        "currency_rates": exchange_rates,
        "stock_prices": stock_prices,
    }
    big_data_json = json.dumps(big_data, ensure_ascii=False, indent=4)
    return big_data_json
