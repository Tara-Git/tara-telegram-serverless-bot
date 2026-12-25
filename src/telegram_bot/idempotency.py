
def is_valid_update_id(update_id: object) -> bool:
    return (
        isinstance(update_id, int)
        and not isinstance(update_id, bool)
        and update_id >= 0
    )


def is_update_processed(
    update_id: int,
    processed_update_ids: set[int],
) -> bool:
    return update_id in processed_update_ids


def mark_update_processed(
    update_id: int,
    processed_update_ids: set[int],
) -> None:
    processed_update_ids.add(update_id)
