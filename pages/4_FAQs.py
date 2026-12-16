"""Frequently asked questions."""

import streamlit as st

from ui.styles import apply_theme

apply_theme()
st.markdown("<div class='section-kicker'>Knowledge base</div>", unsafe_allow_html=True)
st.title("Frequently Asked Questions")
st.caption("Everything teams need to know before running their first repair.")

faqs = [
    ("How do I register?", "Choose Create account, provide a valid company name or join using an invite code, and create a strong password."),
    ("What roles are available?", "Super admin manages the platform, company admin manages employees and projects, and developer repairs assigned projects."),
    ("How does the AI fix bugs?", "It parses pytest failures, locates the source function, asks an LLM, validates the patch, and re-runs tests."),
    ("Is my code safe?", "The agent copies projects into temporary folders. Test files are never edited and secret-like files are skipped."),
    ("Which languages are supported?", "The initial implementation supports Python projects that use pytest."),
    ("Do patches apply automatically?", "Not by default. They enter approval control. Company admins may enable auto-apply for their organization."),
    ("Can I rollback a patch?", "Yes. Approved patches retain an exact FileSnapshot and support one-click rollback."),
    ("Which LLMs are supported?", "Google Gemini, OpenAI, and a fully offline MockLLM for demonstrations."),
    ("Can companies see one another's data?", "No. Projects, users, runs, patches, and chat are all scoped to the user's company."),
    ("What happens if the LLM repeats a patch?", "The loop detects repeated generated code and stops safely instead of entering an infinite loop."),
    ("Can a company chat with all of its projects?", "Yes. PilotChat indexes only that company's project files and retrieves relevant source chunks."),
    ("What is auto-apply?", "An optional company setting that applies validated sandbox patches to real project files while still preserving snapshots."),
]
for question, answer in faqs:
    with st.expander(question):
        st.write(answer)
