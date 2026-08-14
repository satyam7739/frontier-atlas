from pathlib import Path

from src.storage.jsonl_store import JSONLStore


DEFAULT_STORAGE_PATH = Path(
    "data/validated_records.jsonl"
)


class PipelineStore:
    """
    Storage wrapper for validated pipeline records.
    """

    def __init__(
        self,
        path: str | Path = DEFAULT_STORAGE_PATH,
    ):
        self.store = JSONLStore(
            path
        )

    def save(
        self,
        record: dict,
    ) -> bool:
        """
        Save a validated record.

        Returns:
            True  -> stored
            False -> duplicate
        """

        return self.store.append(
            record
        )

    def contains(
        self,
        record: dict,
    ) -> bool:
        """
        Check whether the record already exists.
        """

        return self.store.contains(
            record
        )

    def count(
        self,
    ) -> int:
        """
        Return number of valid records.
        """

        return self.store.count()

    def read_all(
        self,
    ) -> list[dict]:
        """
        Read all valid records.
        """

        return self.store.read_all()