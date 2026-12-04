"""Average CMYK coverage of a PDF rasterized to RGB."""

from __future__ import annotations

from dataclasses import dataclass

import pypdfium2 as pdfium
import pypdfium2.raw as pdfium_c

from backend.cmyk_detector.errors import InvalidPdf
from backend.new_core.values import Percent


__all__ = [
    "CmykCoverage",
    "average_cmyk_coverage",
]

_DPI = 72
_RGB_CHANNELS = 3
_ENCRYPTED_ERR_CODES = (
    pdfium_c.FPDF_ERR_PASSWORD,
    pdfium_c.FPDF_ERR_SECURITY,
)


@dataclass(frozen=True, slots=True)
class CmykCoverage:
    """Mean cyan, magenta, yellow, and black coverage of a PDF, as percents 0–100."""

    cyan: Percent
    magenta: Percent
    yellow: Percent
    black: Percent


def average_cmyk_coverage(pdf: bytes) -> CmykCoverage:
    """Returns the mean CMYK coverage of every pixel of every page at 72 DPI.

    :param pdf: PDF file bytes. Must be readable and unencrypted, with at least one page.

    :raises InvalidPdf: when the bytes are not a readable PDF, the file is encrypted,
        there are no pages, or the raster has no pixels.

    :return: four channel percents, each 0–100.
    """
    try:
        with pdfium.PdfDocument(pdf) as document:
            return _average_from_document(document)
    except pdfium.PdfiumError as err:
        raise InvalidPdf(_message_for_pdfium_error(err)) from err


def _message_for_pdfium_error(err: pdfium.PdfiumError) -> str:
    if err.err_code in _ENCRYPTED_ERR_CODES:
        return "average_cmyk_coverage: encrypted"
    if err.err_code in (pdfium_c.FPDF_ERR_SUCCESS, pdfium_c.FPDF_ERR_PAGE):
        return "average_cmyk_coverage: no pages"
    return "average_cmyk_coverage: not a readable PDF"


def _average_from_document(document: pdfium.PdfDocument) -> CmykCoverage:
    if len(document) == 0:
        raise InvalidPdf("average_cmyk_coverage: no pages")
    cyan_sum = 0.0
    magenta_sum = 0.0
    yellow_sum = 0.0
    black_sum = 0.0
    count = 0
    for page in document:
        try:
            cyan_sum, magenta_sum, yellow_sum, black_sum, count = _accumulate_page(
                page,
                cyan_sum,
                magenta_sum,
                yellow_sum,
                black_sum,
                count,
            )
        finally:
            page.close()
    if count == 0:
        raise InvalidPdf("average_cmyk_coverage: no pages")
    return CmykCoverage(
        cyan=_percent_from_mean(cyan_sum / count),
        magenta=_percent_from_mean(magenta_sum / count),
        yellow=_percent_from_mean(yellow_sum / count),
        black=_percent_from_mean(black_sum / count),
    )


def _accumulate_page(
    page: pdfium.PdfPage,
    cyan_sum: float,
    magenta_sum: float,
    yellow_sum: float,
    black_sum: float,
    count: int,
) -> tuple[float, float, float, float, int]:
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
        for y in range(bitmap.height):
            row = y * stride
            for x in range(bitmap.width):
                offset = row + x * _RGB_CHANNELS
                cyan, magenta, yellow, black = _rgb_to_cmyk_percent(
                    buffer[offset],
                    buffer[offset + 1],
                    buffer[offset + 2],
                )
                cyan_sum += cyan
                magenta_sum += magenta
                yellow_sum += yellow
                black_sum += black
                count += 1
    finally:
        bitmap.close()
    return cyan_sum, magenta_sum, yellow_sum, black_sum, count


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


def _percent_from_mean(mean: float) -> Percent:
    return Percent(max(0, min(100, int(round(mean)))))
