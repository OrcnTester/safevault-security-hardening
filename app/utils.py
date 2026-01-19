from __future__ import annotations

import html


def escape_for_display(text: str) -> str:
    """Basic output encoding to reduce XSS risk when data is rendered in HTML UIs.

    Notes:
    - This API returns JSON, but stored values are often later displayed in UIs.
    - Encoding on output is a safe default for text fields that might be embedded into HTML.
    """
    return html.escape(text, quote=True)
