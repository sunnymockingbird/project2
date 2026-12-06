from datetime import date
from unittest.mock import Mock, patch

import pytest
import requests

from src import external_api


def test_convert_in_rub_rub_currency() -> None:
    """Проверка конвертации, если валюта уже рубли."""
    with patch("src.external_api.requests.get") as mock_get:
        result = external_api.convert_in_rub(
            1500,
            "RUB",
            date(2026, 11, 30),
        )

    assert result == 1500.0
    mock_get.assert_not_called()


def test_convert_in_rub_success() -> None:
    """Проверка успешной конвертации через API."""
    mock_response = Mock()
    mock_response.json.return_value = {
        "success": True,
        "result": 95.567,
    }

    with patch(
        "src.external_api.requests.get",
        return_value=mock_response,
    ) as mock_get:
        result = external_api.convert_in_rub(
            1,
            "USD",
            date(2026, 11, 30),
        )

    assert result == 95.57
    mock_get.assert_called_once()
    mock_response.raise_for_status.assert_called_once()


@pytest.mark.parametrize(
    "response_data",
    [
        {"success": False},
        {"success": True},
        {"success": True, "result": None},
    ],
)
def test_convert_in_rub_invalid_response(response_data: dict) -> None:
    """Проверка некорректного ответа API."""
    mock_response = Mock()
    mock_response.json.return_value = response_data

    with patch(
        "src.external_api.requests.get",
        return_value=mock_response,
    ):
        if response_data == {"success": True, "result": None}:
            with pytest.raises((ValueError, TypeError)):
                external_api.convert_in_rub(
                    1,
                    "USD",
                    date(2026, 11, 30),
                )
        else:
            with pytest.raises(ValueError):
                external_api.convert_in_rub(
                    1,
                    "USD",
                    date(2026, 11, 30),
                )


def test_convert_in_rub_http_error() -> None:
    """Проверка HTTP-ошибки при обращении к API."""
    mock_response = Mock()
    mock_response.raise_for_status.side_effect = requests.HTTPError

    with patch(
        "src.external_api.requests.get",
        return_value=mock_response,
    ):
        with pytest.raises(requests.HTTPError):
            external_api.convert_in_rub(
                1,
                "USD",
                date(2026, 11, 30),
            )


def test_get_stock_price_success() -> None:
    """Проверка успешного получения стоимости акции."""
    mock_response = Mock()
    mock_response.json.return_value = {
        "data": [{"close": 205.567}],
    }

    with patch(
        "src.external_api.requests.get",
        return_value=mock_response,
    ) as mock_get:
        result = external_api.get_stock_price("AAPL")

    assert result == 205.57
    mock_get.assert_called_once()
    mock_response.raise_for_status.assert_called_once()


def test_get_stock_price_missing_name() -> None:
    """Проверка отсутствия названия акции."""
    with pytest.raises(ValueError):
        external_api.get_stock_price("")


def test_get_stock_price_empty_response() -> None:
    """Проверка пустого ответа API."""
    mock_response = Mock()
    mock_response.json.return_value = {"data": []}

    with patch(
        "src.external_api.requests.get",
        return_value=mock_response,
    ):
        with pytest.raises(ValueError):
            external_api.get_stock_price("AAPL")


def test_get_stock_price_http_error() -> None:
    """Проверка HTTP-ошибки при получении стоимости акции."""
    mock_response = Mock()
    mock_response.raise_for_status.side_effect = requests.HTTPError

    with patch(
        "src.external_api.requests.get",
        return_value=mock_response,
    ):
        with pytest.raises(requests.HTTPError):
            external_api.get_stock_price("AAPL")
