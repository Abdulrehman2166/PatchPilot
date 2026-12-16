"""Contact form and super-admin inbox."""

from __future__ import annotations

import re
import streamlit as st

from core.database import SessionLocal
from core.permissions import require_role
from core.models import ContactMessage
from ui.styles import apply_theme

apply_theme()
st.markdown("<div class='section-kicker'>Support</div>", unsafe_allow_html=True)
st.title("Contact the PatchPilot team")
st.caption("Send a question, report an issue or share project feedback.")

with st.form("contact_form"):
    name = st.text_input("Name")
    email = st.text_input("Email")
    subject = st.text_input("Subject")
    message = st.text_area("Message", height=150)
    submitted = st.form_submit_button("Send message", type="primary")

if submitted:
    if len(name.strip()) < 2 or not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        st.error("Please enter a valid name and email.")
    elif len(subject.strip()) < 3 or len(message.strip()) < 10:
        st.error("Subject must be 3+ characters and message 10+ characters.")
    else:
        db = SessionLocal()
        db.add(ContactMessage(name=name.strip(), email=email.strip(), subject=subject.strip(), message=message.strip()))
        db.commit()
        db.close()
        st.success("Thank you. Your message was sent to the PatchPilot team.")

if st.session_state.get("role") == "super_admin" and require_role("super_admin"):
    st.divider()
    st.subheader("Super Admin Inbox")
    db = SessionLocal()
    messages = db.query(ContactMessage).order_by(ContactMessage.created_at.desc()).all()
    for item in messages:
        status = "Resolved" if item.is_resolved else "Open"
        with st.expander(f"{status} · {item.subject} · {item.name}"):
            st.write(item.message)
            st.caption(f"{item.email} | {item.created_at}")
            if not item.is_resolved and st.button("Mark resolved", key=f"resolve_{item.id}"):
                item.is_resolved = True
                db.commit()
                st.rerun()
    db.close()
