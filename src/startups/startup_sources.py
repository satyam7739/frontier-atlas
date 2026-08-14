from dataclasses import dataclass


@dataclass(frozen=True)
class StartupSource:
    name: str
    url: str


STARTUP_SOURCES = [
    StartupSource(
        name="Y Combinator Companies",
        url="https://www.ycombinator.com/companies",
    ),
    StartupSource(
        name="Product Hunt",
        url="https://www.producthunt.com/",
    ),
]