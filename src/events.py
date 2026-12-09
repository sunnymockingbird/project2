import json
import logging
import re
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from src.calculates import calculate_amount, filtered_by_period
from src.views import get_exchange_rates, get_stock_prices

BASE_DIR = Path(__file__).resolve().parent.parent
logger = logging.getLogger(__name__)
(BASE_DIR / "logs").mkdir(parents=True, exist_ok=True)
file_handler = logging.FileHandler(BASE_DIR / "logs" / "reports.log", "w", encoding="utf-8")
file_formatter = logging.Formatter("%(asctime)s %(levelname)s: %(message)s")
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)
logger.setLevel(logging.INFO)

DATE_O = "Дата операции"
CATEGORY = "Категория"
AMOUNT_P = "Сумма платежа"


def get_period(current_date: str, data: pd.DataFrame, period_mode: str = "M") -> tuple[date, date] | None:
    end_date = date.strptime(current_date, "%Y-%m-%d %H:%M:%S")
    if period_mode == "W":
        start_date = end_date - timedelta(days=end_date.weekday())
    elif period_mode == "Y":
        start_date = end_date.replace(day=1, month=1)
    elif period_mode == "ALL":
        data = data.copy()
        pattern = "%d.%m.%Y %H:%M:%S"
        try:
            data[DATE_O] = pd.to_datetime(data[DATE_O], format=pattern)
        except ValueError:
            logger.exception("Неверное значение даты в файле")
            return None
        min_date = data[DATE_O].min()
        if pd.isna(min_date):
            logger.error("В данных отсутствуют даты операций")
            return None
        start_date = min_date.date()
    else:
        start_date = end_date.replace(day=1)
    logger.info("Даты границ периода определены")
    return (start_date, end_date)


def get_expenses_by_category(data: pd.DataFrame) -> tuple[list, list]:
    categories = data.loc[data[AMOUNT_P] < 0][CATEGORY].dropna().unique()
    category_expenses_list = []
    transfers_and_cash = {}
    for category in categories:
        new_data = data.loc[data[CATEGORY] == category]
        amount = round(calculate_amount(new_data))
        if re.search("перевод", category, flags=re.IGNORECASE):
            transfers_and_cash["Переводы"] = transfers_and_cash.get("Переводы", 0) + amount
        elif re.search("наличны", category, flags=re.IGNORECASE):
            transfers_and_cash["Наличные"] = transfers_and_cash.get("Наличные", 0) + amount
        else:
            category_expenses_list.append({"category": category, "amount": amount})
    transfers_and_cash_list = [{"category": k, "amount": v} for k, v in transfers_and_cash.items()]
    transfers_and_cash_list.sort(key=lambda item: item["amount"], reverse=True)
    category_expenses_list.sort(key=lambda item: item["amount"], reverse=True)
    if len(category_expenses_list) > 7:
        new_category_expenses_list = category_expenses_list[:7]
        others = sum((el["amount"] for el in category_expenses_list[7:]))
        new_category_expenses_list.append({"category": "Остальное", "amount": others})
    else:
        new_category_expenses_list = category_expenses_list
    return new_category_expenses_list, transfers_and_cash_list


def get_incomes_by_category(data: pd.DataFrame) -> list:
    categories = data.loc[data[AMOUNT_P] > 0][CATEGORY].dropna().unique()
    category_incomes_list = []
    for category in categories:
        new_data = data.loc[data[CATEGORY] == category]
        amount = round(calculate_amount(new_data, operation_expense=False))
        category_incomes_list.append({"category": category, "amount": amount})
    category_incomes_list.sort(key=lambda item: item["amount"], reverse=True)

    return category_incomes_list


def get_reports(data: pd.DataFrame, current_date: str, period_mode: str) -> str:
    try:
        start_date, end_date = get_period(current_date, data, period_mode)
    except TypeError:
        logger.error("Период не может быть определен")
        return ""
    filtered_data = filtered_by_period(data, start_date, end_date)
    total_expenses = round(calculate_amount(filtered_data))
    main_expenses, transfer_expenses = get_expenses_by_category(filtered_data)
    total_incomes = round(calculate_amount(filtered_data, operation_expense=False))
    incomes = get_incomes_by_category(filtered_data)
    exchange_rates = get_exchange_rates(date.strptime(current_date, "%Y-%m-%d %H:%M:%S"))
    stock_prices = get_stock_prices()
    report_dict = {
        "expenses": {
            "total_amount": total_expenses,
            "main": main_expenses,
            "transfers_and_cash": transfer_expenses,
        },
        "income": {"total_amount": total_incomes, "main": incomes},
        "currency_rates": exchange_rates,
        "stock_prices": stock_prices,
    }
    report_json = json.dumps(report_dict, ensure_ascii=False, indent=4)
    logger.info("JSON-ответ успешно сформирован")
    return report_json
