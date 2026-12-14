"""Compatibility entry point for the original variance dashboard."""
from pathlib import Path

import pandas as pd
import streamlit as st

from analysis_view import render as render_analysis
from variance import Limits


def render(data):
    if "limits" not in st.session_state:
        st.session_state.limits = Limits()
    frames = tuple(pd.read_excel(Path(data) / f"trial_balance_{year}.xlsx", engine="openpyxl")
                   for year in (2024, 2025))
    render_analysis(frames)
