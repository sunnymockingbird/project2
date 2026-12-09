import re
from datetime import date
from functools import wraps

import pandas as pd

from src.external_api import convert_in_rub

DATE_O = "Дата операции"
CATEGORY = "Категория"
AMOUNT_O = "Сумма операции"
CUR_O = "Валюта операции"


def save_report(func=None, filename=None):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)
            file_path = filename or f"{func.__name__}.json"
            result.to_json(file_path, orient="records", force_ascii=False, indent=4)
            return result

        return wrapper

    if func is not None:
        return decorator(func)
    return decorator


@save_report
def spending_by_category(data: pd.DataFrame, category_name, optional_date) -> pd.DataFrame:
    data = data.copy()
    pattern_date = "%d.%m.%Y %H:%M:%S"
    data[DATE_O] = pd.to_datetime(data[DATE_O], format=pattern_date)
    date_report = pd.Timestamp(date.strptime(optional_date, "%Y-%m-%d %H:%M:%S"))
    start_date = date_report - pd.DateOffset(months=3)
    pattern_search = re.compile(category_name, re.IGNORECASE)
    data = data.loc[
        (data[DATE_O] >= start_date)
        & (data[DATE_O] <= date_report)
        & (data[CATEGORY].str.contains(pattern_search, na=False))
    ]
    return data


@save_report
def spending_by_weekday(data: pd.DataFrame, optional_date) -> pd.DataFrame:
    data = data.copy()
    pattern_date = "%d.%m.%Y %H:%M:%S"
    data[DATE_O] = pd.to_datetime(data[DATE_O], format=pattern_date)
    date_report = pd.Timestamp(date.strptime(optional_date, "%Y-%m-%d %H:%M:%S"))
    start_date = date_report - pd.DateOffset(months=3)
    data = data.loc[(data[DATE_O] >= start_date) & (data[DATE_O] <= date_report) & (data[AMOUNT_O] < 0)]
    data["Сумма в рублях"] = data.apply(lambda row: convert_in_rub(row[AMOUNT_O], row[CUR_O], row[DATE_O]), axis=1)
    data["День недели"] = data[DATE_O].dt.day_name()
    data = data.groupby("День недели")["Сумма в рублях"].mean().reset_index()
    return data


@save_report
def spending_by_workday(data: pd.DataFrame, optional_date) -> pd.DataFrame:
    data = data.copy()
    pattern_date = "%d.%m.%Y %H:%M:%S"
    data[DATE_O] = pd.to_datetime(data[DATE_O], format=pattern_date)
    date_report = pd.Timestamp(date.strptime(optional_date, "%Y-%m-%d %H:%M:%S"))
    start_date = date_report - pd.DateOffset(months=3)
    data = data.loc[(data[DATE_O] >= start_date) & (data[DATE_O] <= date_report) & (data[AMOUNT_O] < 0)]
    data["Сумма в рублях"] = data.apply(lambda row: convert_in_rub(row[AMOUNT_O], row[CUR_O], row[DATE_O]), axis=1)
    data["День недели"] = data[DATE_O].dt.weekday.apply(lambda day: "Рабочий" if day < 5 else "Выходной")
    data = data.groupby("День недели")["Сумма в рублях"].mean().reset_index()
    return data
