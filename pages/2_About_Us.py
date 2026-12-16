"""About PatchPilot."""

import streamlit as st

from ui.styles import apply_theme

apply_theme()
st.markdown("<div class='section-kicker'>About the platform</div>", unsafe_allow_html=True)
st.title("Engineering intelligence, with control")
st.markdown("<div class='patchpilot-card'><p style='font-size:1.08rem;line-height:1.8;margin:0'>PatchPilot is a university-grade software engineering platform that combines test execution, AST analysis, retrieval-grounded AI and human review into one transparent repair workflow.</p></div>", unsafe_allow_html=True)
col1, col2, col3 = st.columns(3)
col1.markdown("<div class='patchpilot-card'><div class='feature-icon'>🎯</div><h3>Vision</h3><p>Make test-driven repair faster, safer and easier to understand.</p></div>", unsafe_allow_html=True)
col2.markdown("<div class='patchpilot-card'><div class='feature-icon'>🧭</div><h3>Objectives</h3><p>Diagnose, explain, validate, verify and review every proposed change.</p></div>", unsafe_allow_html=True)
col3.markdown("<div class='patchpilot-card'><div class='feature-icon'>🔐</div><h3>Privacy</h3><p>Keep company code, projects, patches and chat strictly isolated.</p></div>", unsafe_allow_html=True)
st.markdown(
    """
    - Detect and locate Python test failures automatically
    - Generate explainable, validated source patches
    - Keep unapproved fixes outside the original repository
    - Provide complete audit trails and rollback control
    - Support strict multi-company data isolation

    ### How the agent works
    PatchPilot runs pytest in a temporary copy, parses tracebacks, locates an enclosing Python function,
    asks an LLM for a full corrected function, validates syntax, applies the patch only to the sandbox,
    and repeats until tests pass or the iteration limit is reached.

    ### Technology
    Python, Streamlit, SQLAlchemy, SQLite, bcrypt, pytest, AST, difflib, Gemini, OpenAI, and TF-IDF retrieval.

    ### Project team
    - Malka Shujaat
    - Alina
    - Areeba
    - Abdul Rehman

    **Supervisor:** Engr. Samrah Shafique
    """
)
