
from botocore.exceptions import ClientError


def register_update(table, update_id: int) -> bool:
    if (
        not isinstance(update_id, int)
        or isinstance(update_id, bool)
        or update_id < 0
    ):
        raise ValueError("update_id must be a non-negative integer.")

    try:
        table.put_item(
            Item={
                "update_id": update_id,
            },
            ConditionExpression="attribute_not_exists(update_id)",
        )
    except ClientError as error:
        error_code = error.response.get("Error", {}).get("Code")

        if error_code == "ConditionalCheckFailedException":
            return False

        raise

    return True
