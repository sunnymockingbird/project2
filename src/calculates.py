from datetime import date, timedelta

import pandas as pd

from src.external_api import convert_in_rub

CARD_NUM = "Номер карты"
DATE_O = "Дата операции"
CUR_O = "Валюта операции"
CUR_P = "Валюта платежа"
AMOUNT_O = "Сумма операции"
AMOUNT_P = "Сумма платежа"


def calculate_expenses(data: pd.DataFrame, start_date: date, end_date: date, card: str | None = None) -> float:
    """Возвращает сумму трат по карте или в общем по клиенту"""
    data = data.copy()
    if card:
        data = data.loc[data[CARD_NUM] == card]
    pattern = "%d.%m.%Y %H:%M:%S"
    data[DATE_O] = pd.to_datetime(data[DATE_O], format=pattern)
    data = data.loc[
        (data[DATE_O] >= pd.Timestamp(start_date)) & (data[DATE_O] < pd.Timestamp((end_date + timedelta(days=1))))
    ]
    total = 0.0
    for _, row in data.iterrows():
        if row.loc[CUR_P] == "RUB":
            total += row.loc[AMOUNT_P] if row.loc[AMOUNT_P] < 0 else 0
        elif row.loc[CUR_O] == "RUB":
            total += row.loc[AMOUNT_O] if row.loc[AMOUNT_O] < 0 else 0
        else:
            if row.loc[AMOUNT_P] < 0:
                total += convert_in_rub(row.loc[AMOUNT_P], row.loc[CUR_P], row.loc[DATE_O])
    return abs(round(total, 2))
