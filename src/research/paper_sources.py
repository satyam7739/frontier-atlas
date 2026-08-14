from dataclasses import dataclass


@dataclass(frozen=True)
class ResearchSource:
    name: str
    url: str


RESEARCH_SOURCES = [
    ResearchSource(
        name="arXiv AI",
        url="https://export.arxiv.org/api/query?search_query=cat:cs.AI&start=0&max_results=100",
    ),
    ResearchSource(
        name="arXiv Machine Learning",
        url="https://export.arxiv.org/api/query?search_query=cat:cs.LG&start=0&max_results=100",
    ),
    ResearchSource(
        name="arXiv Computation and Language",
        url="https://export.arxiv.org/api/query?search_query=cat:cs.CL&start=0&max_results=100",
    ),
    ResearchSource(
        name="arXiv Computer Vision",
        url="https://export.arxiv.org/api/query?search_query=cat:cs.CV&start=0&max_results=100",
    ),
]