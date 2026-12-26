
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


def claim_update(
    table,
    update_id: int,
    owner_id: str,
    now: int,
    lease_seconds: int = 60,
) -> bool:
    if (
        not isinstance(update_id, int)
        or isinstance(update_id, bool)
        or update_id < 0
    ):
        raise ValueError("update_id must be a non-negative integer.")

    if not isinstance(owner_id, str) or not owner_id.strip():
        raise ValueError("owner_id is required.")

    if (
        not isinstance(now, int)
        or isinstance(now, bool)
        or now < 0
    ):
        raise ValueError("now must be a non-negative integer.")

    if (
        not isinstance(lease_seconds, int)
        or isinstance(lease_seconds, bool)
        or lease_seconds <= 0
    ):
        raise ValueError("lease_seconds must be a positive integer.")

    lease_until = now + lease_seconds

    try:
        table.put_item(
            Item={
                "update_id": update_id,
                "status": "PROCESSING",
                "owner_id": owner_id,
                "lease_until": lease_until,
                "created_at": now,
                "updated_at": now,
                "attempts": 1,
            },
            ConditionExpression="attribute_not_exists(update_id)",
        )
        return True

    except ClientError as error:
        error_code = error.response.get("Error", {}).get("Code")

        if error_code != "ConditionalCheckFailedException":
            raise

    try:
        table.update_item(
            Key={"update_id": update_id},
            UpdateExpression=(
                "SET #status = :processing, "
                "owner_id = :owner, "
                "lease_until = :lease, "
                "updated_at = :now "
                "ADD attempts :one"
            ),
            ConditionExpression=(
                "#status = :retryable "
                "OR #status = :failed "
                "OR (#status = :processing AND lease_until <= :now)"
            ),
            ExpressionAttributeNames={
                "#status": "status",
            },
            ExpressionAttributeValues={
                ":processing": "PROCESSING",
                ":retryable": "RETRYABLE",
                ":failed": "FAILED",
                ":owner": owner_id,
                ":lease": lease_until,
                ":now": now,
                ":one": 1,
            },
        )
        return True

    except ClientError as error:
        error_code = error.response.get("Error", {}).get("Code")

        if error_code == "ConditionalCheckFailedException":
            return False

        raise


def complete_update(
    table,
    update_id: int,
    owner_id: str,
    now: int,
) -> bool:
    try:
        table.update_item(
            Key={"update_id": update_id},
            UpdateExpression=(
                "SET #status = :completed, completed_at = :now "
                "REMOVE lease_until"
            ),
            ConditionExpression=(
                "#status = :processing AND owner_id = :owner"
            ),
            ExpressionAttributeNames={
                "#status": "status",
            },
            ExpressionAttributeValues={
                ":completed": "COMPLETED",
                ":processing": "PROCESSING",
                ":owner": owner_id,
                ":now": now,
            },
        )
        return True

    except ClientError as error:
        error_code = error.response.get("Error", {}).get("Code")

        if error_code == "ConditionalCheckFailedException":
            return False

        raise


def mark_update_retryable(
    table,
    update_id: int,
    owner_id: str,
    now: int,
) -> bool:
    try:
        table.update_item(
            Key={"update_id": update_id},
            UpdateExpression=(
                "SET #status = :retryable, updated_at = :now "
                "REMOVE lease_until"
            ),
            ConditionExpression=(
                "#status = :processing AND owner_id = :owner"
            ),
            ExpressionAttributeNames={
                "#status": "status",
            },
            ExpressionAttributeValues={
                ":retryable": "RETRYABLE",
                ":processing": "PROCESSING",
                ":owner": owner_id,
                ":now": now,
            },
        )
        return True

    except ClientError as error:
        error_code = error.response.get("Error", {}).get("Code")

        if error_code == "ConditionalCheckFailedException":
            return False

        raise
