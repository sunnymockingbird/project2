from datetime import date, timedelta

import pandas as pd

from src.external_api import convert_in_rub

CARD_NUM = "Номер карты"
DATE_O = "Дата операции"
CUR_O = "Валюта операции"
CUR_P = "Валюта платежа"
AMOUNT_O = "Сумма операции"
AMOUNT_P = "Сумма платежа"


def filtered_by_period(data: pd.DataFrame, start_date: date, end_date: date) -> pd.DataFrame:
    data = data.copy()
    pattern = "%d.%m.%Y %H:%M:%S"
    data[DATE_O] = pd.to_datetime(data[DATE_O], format=pattern)
    data = data.loc[
        (data[DATE_O] >= pd.Timestamp(start_date)) & (data[DATE_O] < pd.Timestamp((end_date + timedelta(days=1))))
    ]
    return data


def calculate_amount(data: pd.DataFrame, card: str | None = None, operation_expense: bool = True) -> float:
    """Возвращает сумму трат по карте или в общем по клиенту"""
    if card:
        data = data.loc[data[CARD_NUM] == card]
    total = 0.0
    for _, row in data.iterrows():
        if row.loc[CUR_P] == "RUB":
            amount = row.loc[AMOUNT_P]
        elif row.loc[CUR_O] == "RUB":
            amount = row.loc[AMOUNT_O]
        else:
            amount = convert_in_rub(row.loc[AMOUNT_P], row.loc[CUR_P], row.loc[DATE_O])
        if (operation_expense and amount < 0) or (not operation_expense and amount > 0):
            total += amount
    return abs(round(total, 2))
