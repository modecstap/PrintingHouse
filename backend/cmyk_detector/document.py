"""Average CMYK coverage of a PDF rasterized to RGB."""

from __future__ import annotations

import pypdfium2 as pdfium
import pypdfium2.raw as pdfium_c

from backend.cmyk_detector.coverage import CmykCoverage
from backend.cmyk_detector.errors import InvalidPdf
from backend.new_core.values import Percent


__all__ = [
    "PdfDocument",
]

_DPI = 72
_RGB_CHANNELS = 3
_ENCRYPTED_ERR_CODES = (
    pdfium_c.FPDF_ERR_PASSWORD,
    pdfium_c.FPDF_ERR_SECURITY,
)


class PdfDocument:
    """PDF bytes that report average CMYK coverage of their pages."""

    def __init__(self, pdf: bytes) -> None:
        self._pdf = pdf

    def cmyk_coverage(self) -> CmykCoverage:
        """Returns the mean of each page's CMYK coverage at 72 DPI.

        :raises InvalidPdf: when the bytes are not a readable PDF, the file is encrypted,
            there are no pages, or a raster has no pixels.

        :return: four channel percents, each 0–100, averaged across pages.
        """
        try:
            with pdfium.PdfDocument(self._pdf) as document:
                return _average_from_document(document)
        except pdfium.PdfiumError as err:
            raise InvalidPdf(_message_for_pdfium_error(err)) from err


def _message_for_pdfium_error(err: pdfium.PdfiumError) -> str:
    if err.err_code in _ENCRYPTED_ERR_CODES:
        return "cmyk_coverage: encrypted"
    if err.err_code in (pdfium_c.FPDF_ERR_SUCCESS, pdfium_c.FPDF_ERR_PAGE):
        return "cmyk_coverage: no pages"
    return "cmyk_coverage: not a readable PDF"


def _average_from_document(document: pdfium.PdfDocument) -> CmykCoverage:
    if len(document) == 0:
        raise InvalidPdf("cmyk_coverage: no pages")
    coverages: list[CmykCoverage] = []
    for page in document:
        try:
            coverages.append(_page_coverage(page))
        finally:
            page.close()
    if not coverages:
        raise InvalidPdf("cmyk_coverage: no pages")
    return sum(coverages, start=CmykCoverage.zero()) / len(coverages)


def _page_coverage(page: pdfium.PdfPage) -> CmykCoverage:
    # BGR bitmap + rev_byteorder stores each pixel as R, G, B in buffer.
    bitmap = page.render(
        scale=_DPI / 72,
        rev_byteorder=True,
        fill_color=(255, 255, 255, 255),
        force_bitmap_format=pdfium_c.FPDFBitmap_BGR,
        no_smoothtext=True,
        no_smoothimage=True,
        no_smoothpath=True,
    )
    try:
        buffer = bitmap.buffer
        stride = bitmap.stride
        coverage = CmykCoverage.zero()
        count = 0
        for y in range(bitmap.height):
            row = y * stride
            for x in range(bitmap.width):
                offset = row + x * _RGB_CHANNELS
                coverage = coverage + _pixel_coverage(
                    buffer[offset],
                    buffer[offset + 1],
                    buffer[offset + 2],
                )
                count += 1
    finally:
        bitmap.close()
    if count == 0:
        raise InvalidPdf("cmyk_coverage: no pages")
    return coverage / count


def _pixel_coverage(r8: int, g8: int, b8: int) -> CmykCoverage:
    cyan, magenta, yellow, black = _rgb_to_cmyk_percent(r8, g8, b8)
    return CmykCoverage(
        cyan=_percent(cyan),
        magenta=_percent(magenta),
        yellow=_percent(yellow),
        black=_percent(black),
    )


def _rgb_to_cmyk_percent(r8: int, g8: int, b8: int) -> tuple[float, float, float, float]:
    # RGB→CMYK: K from the max channel; if fully black, C=M=Y=0, else remaining ink is scaled.
    r, g, b = r8 / 255.0, g8 / 255.0, b8 / 255.0
    k = 1.0 - max(r, g, b)
    if k >= 1.0:
        return 0.0, 0.0, 0.0, 100.0
    one_k = 1.0 - k
    return (
        100.0 * (1.0 - r - k) / one_k,
        100.0 * (1.0 - g - k) / one_k,
        100.0 * (1.0 - b - k) / one_k,
        100.0 * k,
    )


def _percent(mean: float) -> Percent:
    return Percent(round(mean))
