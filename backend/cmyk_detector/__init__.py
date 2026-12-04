"""Average CMYK coverage of a PDF rasterized at 72 DPI."""

from backend.cmyk_detector.coverage import CmykCoverage, average_cmyk_coverage
from backend.cmyk_detector.errors import InvalidPdf

__all__ = [
    "InvalidPdf",
    "CmykCoverage",
    "average_cmyk_coverage",
]
