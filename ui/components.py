"""Reusable Streamlit widgets."""

from __future__ import annotations

import difflib

import streamlit as st


def status_badge(status: str) -> str:
    """Return an HTML status badge."""
    normalized = status.lower()
    css = "badge-pass" if normalized in {"passed", "approved", "applied"} else (
        "badge-fail" if normalized in {"failed", "rejected", "rolled_back"} else "badge-pending"
    )
    return f'<span class="{css}">{status.replace("_", " ").title()}</span>'


def metric_card(label: str, value: str, delta: str = "") -> None:
    """Render a metric card."""
    st.metric(label, value, delta or None)


def diff_viewer(original: str, patched: str) -> None:
    """Render a side-by-side HTML diff."""
    html = difflib.HtmlDiff(wrapcolumn=80).make_table(
        original.splitlines(),
        patched.splitlines(),
        fromdesc="Original",
        todesc="Patch",
        context=True,
        numlines=3,
    )
    st.components.v1.html(html, height=420, scrolling=True)


def page_header(title: str, subtitle: str = "") -> None:
    """Render a consistent page heading."""
    st.title(title)
    if subtitle:
        st.caption(subtitle)
