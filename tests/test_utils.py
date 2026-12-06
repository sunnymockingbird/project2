import json
from unittest.mock import mock_open, patch

import pandas as pd
import pytest

from src import utils


def test_read_file_success() -> None:
    """Проверка успешного чтения XLSX-файла."""
    expected = pd.DataFrame({"Сумма": [100, 200]})

    with patch("src.utils.pd.read_excel", return_value=expected):
        result = utils.read_file("test.xlsx")
    assert result is not None
    pd.testing.assert_frame_equal(result, expected)


@pytest.mark.parametrize(
    "error",
    [
        FileNotFoundError,
        PermissionError,
        ValueError,
        ImportError,
    ],
)
def test_read_file_errors(error: BaseException) -> None:
    """Проверка обработки ошибок при чтении файла."""
    with patch("src.utils.pd.read_excel", side_effect=error):
        result = utils.read_file("test.xlsx")

    assert result is None


def test_read_user_settings() -> None:
    """Проверка чтения пользовательских настроек."""
    settings = {
        "user_currencies": ["USD", "EUR"],
        "user_stocks": ["AAPL", "AMZN"],
    }

    with patch(
        "builtins.open",
        mock_open(read_data=json.dumps(settings)),
    ):
        result = utils.read_user_settings()

    assert result.currencies == ["USD", "EUR"]
    assert result.stocks == ["AAPL", "AMZN"]
