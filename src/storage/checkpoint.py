import json
from pathlib import Path


class ProcessingCheckpoint:
    """
    Tracks successfully processed source keys so a batch
    can resume without repeating completed sources.
    """

    def __init__(
        self,
        storage_path: str | Path,
    ):
        storage_path = Path(
            storage_path
        )

        self.path = (
            storage_path.parent
            / f"{storage_path.stem}.checkpoint.json"
        )

        self.path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

    def _load(self) -> set[str]:
        """
        Load processed source keys.
        """

        if not self.path.exists():
            return set()

        try:

            with self.path.open(
                "r",
                encoding="utf-8",
            ) as file:

                data = json.load(file)

        except (
            json.JSONDecodeError,
            OSError,
        ):
            return set()

        if not isinstance(
            data,
            list,
        ):
            return set()

        return {
            str(item)
            for item in data
            if item
        }

    def _save(
        self,
        keys: set[str],
    ) -> None:
        """
        Persist processed keys.
        """

        temporary_path = (
            self.path.with_suffix(
                ".tmp"
            )
        )

        with temporary_path.open(
            "w",
            encoding="utf-8",
        ) as file:

            json.dump(
                sorted(keys),
                file,
                indent=2,
                ensure_ascii=False,
            )

        temporary_path.replace(
            self.path
        )

    @staticmethod
    def make_key(
        source_name: str,
        source_url: str | None = None,
    ) -> str:
        """
        Generate a stable checkpoint key.
        """

        name = (
            source_name
            or ""
        ).strip().lower()

        url = (
            source_url
            or ""
        ).strip().lower()

        return f"{name}|{url}"

    def contains(
        self,
        source_name: str,
        source_url: str | None = None,
    ) -> bool:
        """
        Check whether a source has already
        been successfully processed.
        """

        key = self.make_key(
            source_name,
            source_url,
        )

        return key in self._load()

    def mark_processed(
        self,
        source_name: str,
        source_url: str | None = None,
    ) -> None:
        """
        Mark a source as successfully processed.
        """

        keys = self._load()

        key = self.make_key(
            source_name,
            source_url,
        )

        if key in keys:
            return

        keys.add(key)

        self._save(
            keys
        )

    def clear(self) -> None:
        """
        Remove checkpoint data.
        """

        if self.path.exists():
            self.path.unlink()