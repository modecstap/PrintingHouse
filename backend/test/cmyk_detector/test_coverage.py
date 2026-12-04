"""Tests for cmyk_detector.test_coverage.py.
"""

import pytest

from backend.cmyk_detector import CmykCoverage, InvalidPdf, PdfDocument
from backend.new_core.values import Percent


__all__ = [
    "test_cmyk_coverage_zero_has_no_ink",
    "test_cmyk_coverage_add_sums_channels",
    "test_cmyk_coverage_divide_averages_channels",
    "test_cmyk_coverage_cyan_page",
    "test_cmyk_coverage_red_page",
    "test_cmyk_coverage_black_page",
    "test_cmyk_coverage_white_page",
    "test_cmyk_coverage_two_pages_black_and_white",
    "test_cmyk_coverage_averages_pages_not_pixels",
    "test_cmyk_coverage_rejects_non_pdf",
    "test_cmyk_coverage_rejects_empty_pdf",
    "test_cmyk_coverage_rejects_encrypted_pdf",
]

# Encrypted with user password "secret"; generated locally, stored as bytes only.
_ENCRYPTED_PDF = bytes.fromhex(
    "255044462d312e330a25e2e3cfd30a312030206f626a0a3c3c0a2f50726f647563"
    "6572203c393735386335313535313e0a3e3e0a656e646f626a0a322030206f626a"
    "0a3c3c0a2f54797065202f50616765730a2f436f756e7420310a2f4b696473205b"
    "203420302052205d0a3e3e0a656e646f626a0a332030206f626a0a3c3c0a2f5479"
    "7065202f436174616c6f670a2f50616765732032203020520a3e3e0a656e646f62"
    "6a0a342030206f626a0a3c3c0a2f54797065202f506167650a2f5265736f757263"
    "6573203c3c0a3e3e0a2f4d65646961426f78205b20302e3020302e302037322037"
    "32205d0a2f506172656e742032203020520a3e3e0a656e646f626a0a352030206f"
    "626a0a3c3c0a2f5620320a2f5220330a2f4c656e677468203132380a2f50203432"
    "39343936373239320a2f46696c746572202f5374616e646172640a2f4f203c3065"
    "3532323932356133653465383734633363666163626566353131613733616334"
    "6563326264383635646364336434363237363134393137616266643765343e0a"
    "2f55203c64366231336261623532363839336231653835313836343064343666"
    "6465366232386266346535653465373538613431363430303465353666666661"
    "303130383e0a3e3e0a656e646f626a0a787265660a3020360a3030303030303030"
    "30302036353533352066200a30303030303030303135203030303030206e200a"
    "30303030303030303539203030303030206e200a303030303030303131382030"
    "30303030206e200a30303030303030313637203030303030206e200a30303030"
    "30303030323539203030303030206e200a747261696c65720a3c3c0a2f53697a"
    "6520360a2f526f6f742033203020520a2f496e666f2031203020520a2f4944205b"
    "203c666539623335326537326636656531343130303933393834373434326133"
    "65363e203c666539623335326537326636656531343130303933393834373434"
    "32613365363e205d0a2f456e63727970742035203020520a3e3e0a7374617274"
    "787265660a3437340a2525454f460a"
)


def _assemble_pdf(objects: list[bytes]) -> bytes:
    header = b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n"
    body = header
    offsets = [0]
    for index, obj in enumerate(objects, start=1):
        offsets.append(len(body))
        body += f"{index} 0 obj\n".encode() + obj + b"\nendobj\n"
    xref_pos = len(body)
    xref = f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n"
    for offset in offsets[1:]:
        xref += f"{offset:010d} 00000 n \n"
    trailer = (
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
        f"startxref\n{xref_pos}\n%%EOF\n"
    )
    return body + xref.encode() + trailer.encode()


def _solid_device_rgb_pdf(
    *fills: tuple[int, int, int],
    sizes: tuple[tuple[int, int], ...] | None = None,
) -> bytes:
    kid_refs = " ".join(f"{3 + 2 * index} 0 R" for index in range(len(fills)))
    objects: list[bytes] = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        f"<< /Type /Pages /Kids [{kid_refs}] /Count {len(fills)} >>".encode(),
    ]
    for index, (red, green, blue) in enumerate(fills):
        width, height = (72, 72) if sizes is None else sizes[index]
        content_id = 4 + 2 * index
        objects.append(
            (
                f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {width} {height}] "
                f"/Contents {content_id} 0 R /Resources << >> >>"
            ).encode()
        )
        stream = f"{red} {green} {blue} rg\n0 0 {width} {height} re f\n".encode()
        objects.append(
            f"<< /Length {len(stream)} >>\nstream\n".encode() + stream + b"endstream"
        )
    return _assemble_pdf(objects)


def test_cmyk_coverage_zero_has_no_ink():
    """Handles test cmyk coverage zero has no ink.
    """
    assert CmykCoverage.zero() == CmykCoverage(
        cyan=Percent(0),
        magenta=Percent(0),
        yellow=Percent(0),
        black=Percent(0),
    )


def test_cmyk_coverage_add_sums_channels():
    """Handles test cmyk coverage add sums channels.
    """
    left = CmykCoverage(
        cyan=Percent(10),
        magenta=Percent(20),
        yellow=Percent(30),
        black=Percent(40),
    )
    right = CmykCoverage(
        cyan=Percent(1),
        magenta=Percent(2),
        yellow=Percent(3),
        black=Percent(4),
    )
    assert left + right == CmykCoverage(
        cyan=Percent(11),
        magenta=Percent(22),
        yellow=Percent(33),
        black=Percent(44),
    )


def test_cmyk_coverage_divide_averages_channels():
    """Handles test cmyk coverage divide averages channels.
    """
    total = CmykCoverage(
        cyan=Percent(0),
        magenta=Percent(0),
        yellow=Percent(0),
        black=Percent(100),
    ) + CmykCoverage.zero()
    assert total / 2 == CmykCoverage(
        cyan=Percent(0),
        magenta=Percent(0),
        yellow=Percent(0),
        black=Percent(50),
    )


def test_cmyk_coverage_cyan_page():
    """Handles test cmyk coverage cyan page.
    """
    assert PdfDocument(_solid_device_rgb_pdf((0, 1, 1))).cmyk_coverage() == CmykCoverage(
        cyan=Percent(100),
        magenta=Percent(0),
        yellow=Percent(0),
        black=Percent(0),
    )


def test_cmyk_coverage_red_page():
    """Handles test cmyk coverage red page.
    """
    assert PdfDocument(_solid_device_rgb_pdf((1, 0, 0))).cmyk_coverage() == CmykCoverage(
        cyan=Percent(0),
        magenta=Percent(100),
        yellow=Percent(100),
        black=Percent(0),
    )


def test_cmyk_coverage_black_page():
    """Handles test cmyk coverage black page.
    """
    assert PdfDocument(_solid_device_rgb_pdf((0, 0, 0))).cmyk_coverage() == CmykCoverage(
        cyan=Percent(0),
        magenta=Percent(0),
        yellow=Percent(0),
        black=Percent(100),
    )


def test_cmyk_coverage_white_page():
    """Handles test cmyk coverage white page.
    """
    assert PdfDocument(_solid_device_rgb_pdf((1, 1, 1))).cmyk_coverage() == CmykCoverage(
        cyan=Percent(0),
        magenta=Percent(0),
        yellow=Percent(0),
        black=Percent(0),
    )


def test_cmyk_coverage_two_pages_black_and_white():
    """Handles test cmyk coverage two pages black and white.
    """
    pdf = _solid_device_rgb_pdf((0, 0, 0), (1, 1, 1))
    assert PdfDocument(pdf).cmyk_coverage() == CmykCoverage(
        cyan=Percent(0),
        magenta=Percent(0),
        yellow=Percent(0),
        black=Percent(50),
    )


def test_cmyk_coverage_averages_pages_not_pixels():
    """Handles test cmyk coverage averages pages not pixels.
    """
    pdf = _solid_device_rgb_pdf(
        (0, 0, 0),
        (1, 1, 1),
        sizes=((36, 36), (72, 72)),
    )
    assert PdfDocument(pdf).cmyk_coverage() == CmykCoverage(
        cyan=Percent(0),
        magenta=Percent(0),
        yellow=Percent(0),
        black=Percent(50),
    )


def test_cmyk_coverage_rejects_non_pdf():
    """Handles test cmyk coverage rejects non pdf.
    """
    with pytest.raises(InvalidPdf):
        PdfDocument(b"not-a-pdf").cmyk_coverage()


def test_cmyk_coverage_rejects_empty_pdf():
    """Handles test cmyk coverage rejects empty pdf.
    """
    empty = _assemble_pdf(
        [
            b"<< /Type /Catalog /Pages 2 0 R >>",
            b"<< /Type /Pages /Kids [] /Count 0 >>",
        ]
    )
    with pytest.raises(InvalidPdf):
        PdfDocument(empty).cmyk_coverage()


def test_cmyk_coverage_rejects_encrypted_pdf():
    """Handles test cmyk coverage rejects encrypted pdf.
    """
    with pytest.raises(InvalidPdf):
        PdfDocument(_ENCRYPTED_PDF).cmyk_coverage()
