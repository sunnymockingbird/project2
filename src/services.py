import json
import re
import time
from calendar import monthrange
from datetime import date, timedelta
from math import ceil

import pandas as pd

from src.calculates import filtered_by_period

DATE_O = "Дата операции"
CASHBACK = "Кэшбэк"
CATEGORY = "Категория"
AMOUNT_O = "Сумма операции"
CUR_O = "Валюта операции"
DESCRIPTION = "Описание"


def analyze_cashback_categories(data: pd.DataFrame, year: int, month: int) -> str:
    data = data.copy()
    start_date = date(year=year, month=month, day=1)
    end_date = date(year=year, month=month, day=monthrange(year, month)[1])
    data = filtered_by_period(data, start_date, end_date)
    data = data.loc[data[CASHBACK].notnull() & data[CATEGORY].notnull()]
    categories_dict = data.groupby(CATEGORY)[CASHBACK].sum().nlargest(3).to_dict()
    categories_json = json.dumps(categories_dict, ensure_ascii=False, indent=4)
    return categories_json


def get_dicts_for_investment(data: pd.DataFrame) -> list[dict]:
    transaction_list = data.loc[data[CUR_O] == "RUB", [DATE_O, AMOUNT_O]].copy()
    transaction_list[DATE_O] = pd.to_datetime(transaction_list[DATE_O], format="%d.%m.%Y %H:%M:%S").dt.strftime(
        "%Y-%m-%d"
    )
    return transaction_list.to_dict(orient="records")


def investment_bank(month: str, transactions: list[dict], limit: int) -> int | float:
    year, month_num = [int(el) for el in month.split("-")]
    savings = 0
    for el in transactions:
        tr_time = time.strptime(el[DATE_O], "%Y-%m-%d")
        if tr_time.tm_year == year and tr_time.tm_mon == month_num:
            expense = -el[AMOUNT_O]
            if expense > 0:
                delta = ceil(expense / limit) * limit - expense
                savings += delta
    return savings


def simple_search(data: pd.DataFrame, key_word: str, current_date: str) -> str:
    data = data.copy()
    pattern_date = "%d.%m.%Y %H:%M:%S"
    data[DATE_O] = pd.to_datetime(data[DATE_O], format=pattern_date)
    end_date = date.strptime(current_date, "%Y-%m-%d %H:%M:%S")
    data = data.loc[data[DATE_O] < pd.Timestamp(end_date + timedelta(days=1))]
    data[DATE_O] = data[DATE_O].dt.strftime("%d.%m.%Y %H:%M:%S")
    pattern = re.compile(key_word, re.IGNORECASE)
    new_data = data.loc[
        data[DESCRIPTION].str.contains(pattern, na=False) | data[CATEGORY].str.contains(pattern, na=False)
    ].to_dict(orient="records")
    if new_data:
        return json.dumps(new_data, ensure_ascii=False, indent=4)
    else:
        return json.dumps([])


def search_phone_numbers(data: pd.DataFrame, current_date: str) -> str:
    data = data.copy()
    pattern_date = "%d.%m.%Y %H:%M:%S"
    data[DATE_O] = pd.to_datetime(data[DATE_O], format=pattern_date)
    end_date = date.strptime(current_date, "%Y-%m-%d %H:%M:%S")
    data = data.loc[data[DATE_O] < pd.Timestamp(end_date + timedelta(days=1))]
    data[DATE_O] = data[DATE_O].dt.strftime("%d.%m.%Y %H:%M:%S")
    pattern = re.compile(r"(?<!\d)(?:\+7|8)[\s-]*\(?\d{3}\)?[\s-]*\d{3}[\s-]*\d{2}[\s-]*\d{2}(?!\d)")
    new_data = data.loc[data[DESCRIPTION].str.contains(pattern, na=False)].to_dict(orient="records")
    if new_data:
        return json.dumps(new_data, ensure_ascii=False, indent=4)
    else:
        return json.dumps([])


def search_transactions_p2p(data: pd.DataFrame, current_date: str) -> str:
    data = data.copy()
    pattern_date = "%d.%m.%Y %H:%M:%S"
    data[DATE_O] = pd.to_datetime(data[DATE_O], format=pattern_date)
    end_date = date.strptime(current_date, "%Y-%m-%d %H:%M:%S")
    data = data.loc[data[DATE_O] < pd.Timestamp(end_date + timedelta(days=1))]
    data[DATE_O] = data[DATE_O].dt.strftime("%d.%m.%Y %H:%M:%S")
    pattern_str = re.compile("Переводы", re.IGNORECASE)
    pattern_name = re.compile(r"[А-ЯЁ][а-яё]+\s[А-ЯЁ]\.")
    new_data = data.loc[
        data[CATEGORY].str.contains(pattern_str, na=False) & data[DESCRIPTION].str.contains(pattern_name, na=False)
    ].to_dict(orient="records")
    if new_data:
        return json.dumps(new_data, ensure_ascii=False, indent=4)
    else:
        return json.dumps([])
