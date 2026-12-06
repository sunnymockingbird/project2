from pathlib import Path

from src.utils import read_file
from src.views import get_main_page

BASE_DIR = Path(__file__).resolve().parent.parent
current = input("Текущая дата")
data = read_file(str(BASE_DIR / "data" / "Operations.xlsx"))

if data is not None:
    print(get_main_page(data, current))
