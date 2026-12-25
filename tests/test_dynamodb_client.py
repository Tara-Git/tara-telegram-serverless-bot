
from unittest.mock import patch, MagicMock

from src.telegram_bot.dynamodb_client import get_dynamodb_table


@patch("src.telegram_bot.dynamodb_client.boto3.resource")
@patch("src.telegram_bot.dynamodb_client.get_dynamodb_table_name")
def test_get_dynamodb_table_uses_configured_table_name(
    mock_get_name,
    mock_resource,
):
    mock_get_name.return_value = "ProcessedUpdates"

    mock_dynamodb = MagicMock()
    mock_table = MagicMock()

    mock_dynamodb.Table.return_value = mock_table
    mock_resource.return_value = mock_dynamodb

    result = get_dynamodb_table()

    mock_resource.assert_called_once_with("dynamodb")
    mock_dynamodb.Table.assert_called_once_with("ProcessedUpdates")
    assert result is mock_table


@patch("src.telegram_bot.dynamodb_client.boto3.resource")
@patch("src.telegram_bot.dynamodb_client.get_dynamodb_table_name")
def test_get_dynamodb_table_propagates_config_error(
    mock_get_name,
    mock_resource,
):
    mock_get_name.side_effect = ValueError("Missing table name.")

    try:
        get_dynamodb_table()
    except ValueError:
        pass
    else:
        raise AssertionError("Expected ValueError")

    mock_resource.assert_not_called()
