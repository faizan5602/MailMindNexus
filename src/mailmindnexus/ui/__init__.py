"""Helpers for loading packaged Kivy layouts."""

from pathlib import Path

from kivy.lang import Builder


def load_layout(filename: str) -> None:
    """Load a Kivy layout from this package's UI directory."""
    layout_path = Path(__file__).resolve().parent / filename
    Builder.load_file(str(layout_path))