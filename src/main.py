import json
from datetime import date
from pathlib import Path

import pandas as pd

from src.events import get_reports
from src.reports import spending_by_category, spending_by_weekday, spending_by_workday
from src.services import (
    analyze_cashback_categories,
    get_dicts_for_investment,
    investment_bank,
    search_phone_numbers,
    search_transactions_p2p,
    simple_search,
)
from src.utils import read_file
from src.views import get_exchange_rates, get_info_for_cards, get_stock_prices, get_top_transactions, greet

BASE_DIR = Path(__file__).resolve().parent.parent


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


def view_events(data: pd.DataFrame, current_date: str, period_mode: str = "M") -> str:
    info = get_reports(data, current_date, period_mode)
    return info


def view_services(data: pd.DataFrame, service: str, year: int, month: int, current_date: str) -> str | int | float:
    if service == "Анализ категорий кэшбэка":
        info = analyze_cashback_categories(data, year, month)
    elif service == "Инвесткопилка":
        limit = int(input())
        transactions = get_dicts_for_investment(data)
        info = investment_bank(f"{year}-{month:02d}", transactions, limit)
    elif service == "Простой поиск":
        key_word = input()
        info = simple_search(data, current_date, key_word)
    elif service == "Поиск по телефонным номерам":
        info = search_phone_numbers(data, current_date)
    elif service == "Поиск переводов физическим лицам":
        info = search_transactions_p2p(data, current_date)
    else:
        return ""
    return info


def view_reports(data: pd.DataFrame, category_name: str, current_date: str) -> dict:
    report_by_category = spending_by_category(data, category_name, optional_date=current_date)
    report_by_weekday = spending_by_weekday(data, optional_date=current_date)
    report_by_workday = spending_by_workday(data, optional_date=current_date)
    return {
        "spending_by_category": report_by_category,
        "spending_by_weekday": report_by_weekday,
        "spending_by_workday": report_by_workday,
    }


def main() -> None:
    """Точка входа в приложение."""
    current_datetime = input("Текущая дата: ")
    data = read_file(str(BASE_DIR / "data" / "Operations.xlsx"))

    main_page = get_main_page(data, current_datetime)
    print(main_page)


if __name__ == "__main__":
    main()
