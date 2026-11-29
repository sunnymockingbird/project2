import logging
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


def read_file(file_path: str) -> list[dict] | None:
    """Возвращает содержимое файла XLSX в виде списка"""
    try:
        data = pd.read_excel(file_path).to_dict(orient="records")
        logger.info(f"Открыт файл {file_path} для чтения")
        return data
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
