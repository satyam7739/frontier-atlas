from datetime import datetime

from src.ingestion.models import (
    SourceConfig,
)

from src.ingestion.llm_ingestion import (
    LLMIngestionPipeline,
)

from src.storage.pipeline_store import (
    PipelineStore,
)

from src.storage.checkpoint import (
    ProcessingCheckpoint,
)


class BatchIngestion:
    """
    Process multiple sources with checkpoint/resume support.
    """

    def __init__(
        self,
        store: PipelineStore,
        pipeline: LLMIngestionPipeline | None = None,
    ):
        self.store = store

        self.pipeline = (
            pipeline
            if pipeline is not None
            else LLMIngestionPipeline()
        )

        self.checkpoint = (
            ProcessingCheckpoint(
                str(store.store.path)
            )
        )

    async def run(
        self,
        sources: list[SourceConfig],
        *,
        now: datetime | None = None,
    ) -> dict:

        total = len(sources)

        successful = 0
        stored = 0
        duplicates = 0
        skipped = 0
        failed = 0

        errors = []

        # --------------------------------
        # Process one source at a time
        # --------------------------------

        for source in sources:

            source_name = source.name
            source_url = source.url

            # --------------------------------
            # Check checkpoint
            # --------------------------------

            if self.checkpoint.contains(
                source_name,
                source_url,
            ):

                skipped += 1

                continue

            # --------------------------------
            # Run LLM ingestion
            # --------------------------------

            try:

                results = await self.pipeline.run(
                    [source],
                    now=now,
                )

            except Exception as error:

                failed += 1

                errors.append(
                    {
                        "source": source_name,
                        "error": str(error),
                    }
                )

                continue

            if not results:

                failed += 1

                errors.append(
                    {
                        "source": source_name,
                        "error": [
                            "No ingestion result"
                        ],
                    }
                )

                continue

            result = results[0]

            # --------------------------------
            # Handle failure
            # --------------------------------

            if not result.success:

                failed += 1

                errors.append(
                    {
                        "source": source_name,
                        "error": result.errors,
                    }
                )

                # IMPORTANT:
                # Do NOT checkpoint failures.
                continue

            successful += 1

            record = result.record

            if not isinstance(
                record,
                dict,
            ):

                failed += 1

                errors.append(
                    {
                        "source": source_name,
                        "error": [
                            "Missing validated record"
                        ],
                    }
                )

                continue

            # --------------------------------
            # Duplicate check
            # --------------------------------

            if self.store.contains(
                record
            ):

                duplicates += 1

                self.checkpoint.mark_processed(
                    source_name,
                    source_url,
                )

                continue

            # --------------------------------
            # Save
            # --------------------------------

            try:

                was_stored = self.store.save(
                    record
                )

            except Exception as error:

                failed += 1

                errors.append(
                    {
                        "source": source_name,
                        "error": str(error),
                    }
                )

                continue

            if was_stored:

                stored += 1

            else:

                duplicates += 1

            # --------------------------------
            # Mark checkpoint ONLY after
            # successful processing/storage
            # --------------------------------

            self.checkpoint.mark_processed(
                source_name,
                source_url,
            )

        return {
            "total": total,
            "successful": successful,
            "stored": stored,
            "duplicates": duplicates,
            "skipped": skipped,
            "failed": failed,
            "errors": errors,
        }