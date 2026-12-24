"""Compare a CV with job ads and rank the missing skills."""
from .core import Result, analyze, extract_skills, load_taxonomy

__all__ = ["Result", "analyze", "extract_skills", "load_taxonomy"]
