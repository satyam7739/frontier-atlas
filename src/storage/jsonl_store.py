import json
import os
from pathlib import Path
from typing import Any


class JSONLStore:
    """
    Persistent JSONL storage with duplicate protection.
    Uses recordId as the primary identity.
    """

    def __init__(
        self,
        path: str | Path,
    ):
        self.path = Path(path)

        self.path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

    def _load_existing_keys(self) -> set[str]:
        """
        Load record IDs already stored.
        """

        keys = set()

        if not self.path.exists():
            return keys

        with self.path.open(
            "r",
            encoding="utf-8",
        ) as file:

            for line in file:

                line = line.strip()

                if not line:
                    continue

                try:
                    record = json.loads(line)

                except json.JSONDecodeError:
                    continue

                key = self._record_key(
                    record
                )

                if key:
                    keys.add(key)

        return keys

    @staticmethod
    def _record_key(
        record: dict[str, Any],
    ) -> str | None:
        """
        Get the stable record ID.
        """

        record_id = record.get(
            "recordId"
        )

        if not isinstance(
            record_id,
            str,
        ):
            return None

        record_id = record_id.strip()

        if not record_id:
            return None

        return record_id

    def append(
        self,
        record: dict[str, Any],
    ) -> bool:
        """
        Append one record.

        Returns:
            True  -> stored
            False -> duplicate
        """

        key = self._record_key(
            record
        )

        if key is None:
            raise ValueError(
                "Record must contain "
                "recordId"
            )

        existing_keys = (
            self._load_existing_keys()
        )

        if key in existing_keys:
            return False

        line = (
            json.dumps(
                record,
                ensure_ascii=False,
            )
            + "\n"
        )

        with self.path.open(
            "a",
            encoding="utf-8",
        ) as file:

            file.write(line)

            file.flush()

            os.fsync(
                file.fileno()
            )

        return True

    def read_all(
        self,
    ) -> list[dict[str, Any]]:
        """
        Read all valid records.
        """

        if not self.path.exists():
            return []

        records = []

        with self.path.open(
            "r",
            encoding="utf-8",
        ) as file:

            for line in file:

                line = line.strip()

                if not line:
                    continue

                try:
                    records.append(
                        json.loads(line)
                    )

                except json.JSONDecodeError:
                    continue

        return records

    def count(
        self,
    ) -> int:
        """
        Return the number of valid records.
        """

        return len(
            self.read_all()
        )

    def contains(
        self,
        record: dict[str, Any],
    ) -> bool:
        """
        Check whether the record ID
        already exists.
        """

        key = self._record_key(
            record
        )

        if key is None:
            return False

        existing_keys = (
            self._load_existing_keys()
        )

        return key in existing_keys