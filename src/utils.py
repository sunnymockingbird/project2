import json
import logging
from collections import namedtuple
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
logger = logging.getLogger(__name__)
(BASE_DIR / "logs").mkdir(parents=True, exist_ok=True)
file_handler = logging.FileHandler(BASE_DIR / "logs" / "utils.log", "w", encoding="utf-8")
file_formatter = logging.Formatter("%(asctime)s %(levelname)s: %(message)s")
file_handler.setFormatter(file_formatter)
logger.addHandler(file_handler)
logger.setLevel(logging.INFO)


def read_file(file_path: str) -> pd.DataFrame | None:
    """Возвращает содержимое файла XLSX в виде DataFrame"""
    try:
        excel_data = pd.read_excel(file_path)
        logger.info(f"Открыт файл {file_path} для чтения")
        return excel_data
    except FileNotFoundError:
        logger.exception(f"Указанный файл {file_path} не найден")
        return None
    except PermissionError:
        logger.exception(f"Нет прав доступа к файлу {file_path}")
        return None
    except ValueError:
        logger.exception(f"Неподходящий формат, некорректные параметры или проблемы с содержимым файла {file_path}")
        return None
    except ImportError:
        logger.exception("Не установлен openpyxl")
        return None


UserSettings = namedtuple("UserSettings", ["currencies", "stocks"])


def read_user_settings() -> UserSettings:
    """Возвращает список валют и акций из настроек пользователя"""
    path_to_file = BASE_DIR / "user_settings.json"
    with open(path_to_file, "r", encoding="utf-8") as json_file:
        data = json.load(json_file)
        currency_list = data["user_currencies"]
        stocks_list = data["user_stocks"]
        user_settings = UserSettings(currency_list, stocks_list)
        return user_settings
