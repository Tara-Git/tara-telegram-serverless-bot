
import boto3

from src.telegram_bot.config import (
    get_dynamodb_table_name,
    get_games_table_name,
)


def get_dynamodb_table():
    table_name = get_dynamodb_table_name()
    dynamodb = boto3.resource("dynamodb")

    return dynamodb.Table(table_name)


def get_games_table():
    table_name = get_games_table_name()
    dynamodb = boto3.resource("dynamodb")

    return dynamodb.Table(table_name)
