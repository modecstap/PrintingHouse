"""Average CMYK coverage of a PDF rasterized at 72 DPI."""

from backend.cmyk_detector.coverage import CmykCoverage
from backend.cmyk_detector.document import PdfDocument
from backend.cmyk_detector.errors import InvalidPdf

__all__ = [
    "InvalidPdf",
    "CmykCoverage",
    "PdfDocument",
]
