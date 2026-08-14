from dataclasses import dataclass
from enum import Enum


class SourceType(str, Enum):
    STARTUPS = "STARTUPS"
    PRODUCTS = "PRODUCTS"
    RESEARCH = "RESEARCH"
    JOBS = "JOBS"
    NEWS = "NEWS"


@dataclass(frozen=True)
class SourceConfig:
    name: str
    url: str
    source_type: SourceType
    enabled: bool = True