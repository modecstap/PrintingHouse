"""Errors from average CMYK coverage of a PDF."""


__all__ = [
    "InvalidPdf",
]


class InvalidPdf(Exception):
    """Reports that the input is not a readable, unencrypted PDF with pages."""
