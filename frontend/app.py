"""
ResumeAI - Streamlit frontend

The frontend calls the FastAPI backend for PDF parsing and chat.
It does not call Groq directly, so the Groq API key stays on the backend.
"""

import os
from typing import Any

import requests
import streamlit as st

# ---------------------------------------------------------------------
# 1. Page setup and visual styling
# ---------------------------------------------------------------------

st.set_page_config(
    page_title="ResumeAI | Intelligent Resume Chat",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

def get_backend_url():
    # First, check environment variables
    env_url = os.getenv("BACKEND_URL")

    if env_url:
        return env_url.rstrip("/")

    # Then check Streamlit secrets
    try:
        return st.secrets.get(
            "BACKEND_URL",
            "http://127.0.0.1:8000"
        ).rstrip("/")

    except (FileNotFoundError, st.errors.StreamlitSecretNotFoundError):
        return "http://127.0.0.1:8000"


API_BASE_URL = get_backend_url()

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

    :root {
        --bg: #0b1020;
        --panel: #121a2b;
        --panel-2: #172238;
        --border: rgba(148, 163, 184, .16);
        --muted: #94a3b8;
        --text: #edf2ff;
        --accent: #9b8cff;
        --accent-2: #6d5dfc;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp {
        background:
            radial-gradient(circle at 85% 0%, rgba(109,93,252,.12), transparent 27%),
            #0b1020;
        color: var(--text);
    }

    [data-testid="stHeader"] {
        background: rgba(11,16,32,.75);
    }

    [data-testid="stSidebar"] {
        background: #0e1627;
        border-right: 1px solid var(--border);
    }

    .block-container {
        max-width: 1440px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    h1, h2, h3 {
        font-family: 'Space Grotesk', sans-serif !important;
        letter-spacing: -.035em;
        color: #f4f6ff;
    }

    .brand {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.25rem;
        font-weight: 700;
        color: #f8fafc;
        letter-spacing: -.04em;
    }

    .brand span { color: #a99cff; }

    .eyebrow {
        color: #a99cff;
        text-transform: uppercase;
        letter-spacing: .16em;
        font-size: .72rem;
        font-weight: 700;
    }

    .hero {
        background: linear-gradient(115deg, rgba(109,93,252,.18), rgba(24,35,58,.85));
        border: 1px solid rgba(167,139,250,.23);
        border-radius: 22px;
        padding: 28px 30px;
        margin: 8px 0 22px 0;
    }

    .hero-title {
        font-family: 'Space Grotesk', sans-serif;
        font-size: clamp(1.8rem, 4vw, 2.7rem);
        line-height: 1.1;
        font-weight: 700;
        color: #f8fafc;
        margin: 8px 0;
    }

    .hero-copy {
        color: #b6c2d8;
        font-size: .98rem;
        max-width: 720px;
        line-height: 1.65;
    }

    .surface {
        background: linear-gradient(145deg, #141e31, #111a2a);
        border: 1px solid var(--border);
        border-radius: 18px;
        padding: 20px;
        height: 100%;
    }

    .metric-label {
        color: #9aa9c0;
        font-size: .82rem;
        margin-bottom: 5px;
    }

    .metric-value {
        color: #f8fafc;
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.8rem;
        font-weight: 700;
    }

    .muted { color: #9aa9c0; }

    .skill-chip {
        display: inline-block;
        padding: 7px 11px;
        margin: 4px 5px 4px 0;
        border-radius: 999px;
        color: #d9d3ff;
        background: rgba(139, 124, 255, .12);
        border: 1px solid rgba(167,139,250,.22);
        font-size: .82rem;
    }

    .section-heading {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 1.12rem;
        font-weight: 600;
        color: #f1f5ff;
        margin: 10px 0 12px 0;
    }

    .stButton > button {
        border-radius: 11px;
        border: 1px solid rgba(167,139,250,.25);
        background: rgba(139,124,255,.10);
        color: #e9e5ff;
        transition: all .18s ease;
    }

    .stButton > button:hover {
        border-color: #a99cff;
        background: rgba(139,124,255,.2);
        color: white;
    }

    .stButton > button[kind="primary"] {
        background: linear-gradient(100deg, #7465f5, #927efc);
        border: none;
        color: white;
    }

    [data-testid="stFileUploader"] {
        background: rgba(19,29,47,.7);
        border: 1px dashed rgba(167,139,250,.4);
        border-radius: 14px;
        padding: 12px;
    }

    [data-testid="stChatMessage"] {
        background: rgba(20,30,49,.78);
        border: 1px solid var(--border);
        border-radius: 15px;
        padding: 12px 15px;
    }

    .stTextInput input, .stTextArea textarea {
        background: #111a2b !important;
        color: #f8fafc !important;
        border-color: var(--border) !important;
        border-radius: 10px !important;
    }

    hr { border-color: var(--border); }

    #MainMenu, footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------
# 2. Session state: data that should survive Streamlit reruns
# ---------------------------------------------------------------------

def initialize_state() -> None:
    """Create session-state values only when they do not already exist."""
    defaults = {
        "session_id": None,
        "filename": None,
        "resume": None,
        "messages": [],
        "last_error": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


initialize_state()


# ---------------------------------------------------------------------
# 3. API helper functions
# ---------------------------------------------------------------------

def api_error_message(response: requests.Response) -> str:
    """Extract a readable error from a FastAPI response."""
    try:
        payload = response.json()
        detail = payload.get("detail", payload)
        return str(detail)
    except ValueError:
        return response.text or f"Request failed ({response.status_code})."


def upload_resume(uploaded_file) -> dict[str, Any]:
    """Send the uploaded PDF to FastAPI and receive parsed resume data."""
    files = {
        "file": (
            uploaded_file.name,
            uploaded_file.getvalue(),
            "application/pdf",
        )
    }
    response = requests.post(
        f"{API_BASE_URL}/resumes",
        files=files,
        timeout=180,
    )

    if not response.ok:
        raise RuntimeError(api_error_message(response))

    return response.json()


def send_question(session_id: str, question: str) -> str:
    """Send a question to the backend and return the chatbot answer."""
    response = requests.post(
        f"{API_BASE_URL}/chat",
        json={
            "session_id": session_id,
            "question": question,
        },
        timeout=120,
    )

    if not response.ok:
        raise RuntimeError(api_error_message(response))

    return response.json()["answer"]


def delete_backend_session(session_id: str) -> None:
    """Ask the backend to remove a candidate session."""
    try:
        requests.delete(
            f"{API_BASE_URL}/resumes/{session_id}",
            timeout=15,
        )
    except requests.RequestException:
        # Local UI state can still be cleared if the backend is unavailable.
        pass


# ---------------------------------------------------------------------
# 4. Small display helpers
# ---------------------------------------------------------------------

def safe_text(value: Any, fallback: str = "Not provided") -> str:
    """Return a display-friendly string for optional values."""
    if value is None or value == "":
        return fallback
    return str(value)


def render_skill_chips(skills: list[str]) -> None:
    """Display skills as compact pill-shaped labels."""
    if not skills:
        st.caption("No skills were extracted.")
        return

    chips = "".join(
        f'<span class="skill-chip">{skill}</span>'
        for skill in skills
    )
    st.markdown(chips, unsafe_allow_html=True)


def render_resume_dashboard(resume: dict[str, Any]) -> None:
    """Render the candidate profile and extracted resume sections."""
    name = safe_text(resume.get("name"), "Candidate")
    email = safe_text(resume.get("email"))
    phone = safe_text(resume.get("phone"))
    experience = resume.get("total_experience_years")
    experience_label = (
        f"{experience:g} years" if isinstance(experience, (int, float))
        else "Not specified"
    )

    st.markdown('<div class="section-heading">Candidate overview</div>', unsafe_allow_html=True)

    st.markdown(
        f"""
        <div class="surface">
            <div class="eyebrow">Candidate profile</div>
            <div style="font-family:Space Grotesk;font-size:1.65rem;font-weight:700;margin:7px 0 5px">
                {name}
            </div>
            <div class="muted">{email} &nbsp; · &nbsp; {phone}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns(3)
    metrics = [
        (col1, "Total experience", experience_label),
        (col2, "Skills identified", str(len(resume.get("skills", [])))),
        (col3, "Work experiences", str(len(resume.get("experiences", [])))),
    ]
    for column, label, value in metrics:
        with column:
            st.markdown(
                f"""
                <div class="surface">
                    <div class="metric-label">{label}</div>
                    <div class="metric-value">{value}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    left, right = st.columns([1.1, 1])

    with left:
        st.markdown('<div class="section-heading">Technical & professional skills</div>', unsafe_allow_html=True)
        with st.container(border=True):
            render_skill_chips(resume.get("skills", []))

        st.markdown('<div class="section-heading">Education</div>', unsafe_allow_html=True)
        with st.container(border=True):
            education = resume.get("education", [])
            if education:
                for item in education:
                    st.markdown(f"- {item}")
            else:
                st.caption("No education details were extracted.")

        st.markdown('<div class="section-heading">Certifications</div>', unsafe_allow_html=True)
        with st.container(border=True):
            certifications = resume.get("certifications", [])
            if certifications:
                for item in certifications:
                    st.markdown(f"- {item}")
            else:
                st.caption("No certifications were extracted.")

    with right:
        st.markdown('<div class="section-heading">Work experience</div>', unsafe_allow_html=True)
        experiences = resume.get("experiences", [])
        if experiences:
            for index, item in enumerate(experiences, start=1):
                role = safe_text(item.get("role"), "Role not specified")
                company = safe_text(item.get("company"), "Company not specified")
                duration = safe_text(item.get("duration"), "Duration not specified")
                with st.expander(f"{role} · {company}", expanded=(index == 1)):
                    st.caption(duration)
                    st.write(safe_text(item.get("description"), "No description provided."))
                    used = item.get("skills_used", [])
                    if used:
                        st.markdown("**Skills used**")
                        render_skill_chips(used)
        else:
            with st.container(border=True):
                st.caption("No work experience was extracted.")

        st.markdown('<div class="section-heading">Projects</div>', unsafe_allow_html=True)
        with st.container(border=True):
            projects = resume.get("projects", [])
            if projects:
                for project in projects:
                    st.markdown(f"- {project}")
            else:
                st.caption("No projects were extracted.")


# ---------------------------------------------------------------------
# 5. Sidebar: branding, upload, and candidate session controls
# ---------------------------------------------------------------------

with st.sidebar:
    st.markdown(
        '<div class="brand">Resume<span>AI</span> ✦</div>',
        unsafe_allow_html=True,
    )
    st.caption("Intelligent resume analysis")
    st.divider()

    st.markdown("#### Upload a candidate")
    uploaded_file = st.file_uploader(
        "Choose a PDF resume",
        type=["pdf"],
        help="Upload a text-based PDF. Maximum size is controlled by the backend.",
    )

    if st.button(
        "Parse resume",
        type="primary",
        use_container_width=True,
        disabled=uploaded_file is None,
    ):
        with st.spinner("Reading resume and extracting candidate information..."):
            try:
                result = upload_resume(uploaded_file)

                # Replace the active candidate with the newly parsed resume.
                st.session_state.session_id = result["session_id"]
                st.session_state.filename = result["filename"]
                st.session_state.resume = result["resume"]
                st.session_state.messages = []
                st.session_state.last_error = None

                st.success("Resume parsed successfully.")
                st.rerun()

            except requests.RequestException:
                st.error(
                    "Could not reach the backend. Check that the FastAPI "
                    "service is running and BACKEND_URL is correct."
                )
            except Exception as exc:
                st.error(str(exc))

    if st.session_state.session_id:
        st.divider()
        st.markdown("#### Active candidate")
        st.write(f"📄 {st.session_state.filename}")
        st.caption("Resume parsed and ready for questions.")

        if st.button("Start a new candidate", use_container_width=True):
            delete_backend_session(st.session_state.session_id)
            st.session_state.session_id = None
            st.session_state.filename = None
            st.session_state.resume = None
            st.session_state.messages = []
            st.rerun()

    st.divider()
    st.caption("Powered by FastAPI · Groq · Streamlit")


# ---------------------------------------------------------------------
# 6. Main page header
# ---------------------------------------------------------------------

st.markdown(
    """
    <div class="hero">
        <div class="eyebrow">AI-powered candidate intelligence</div>
        <div class="hero-title">Your resume, <span style="color:#aa9cff">understood.</span></div>
        <div class="hero-copy">
            Upload a candidate's resume, explore a structured profile,
            and ask natural-language questions. ResumeAI keeps answers
            grounded in the information extracted from the document.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------
# 7. Empty state: show instructions before a resume is uploaded
# ---------------------------------------------------------------------

if not st.session_state.resume:
    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            """
            <div class="surface">
                <div style="font-size:1.6rem">📄</div>
                <div class="section-heading">1. Upload a resume</div>
                <p class="muted">
                    Choose a candidate's PDF from the sidebar.
                    The backend extracts the text and structures it with AI.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            """
            <div class="surface">
                <div style="font-size:1.6rem">💬</div>
                <div class="section-heading">2. Start a conversation</div>
                <p class="muted">
                    Ask about skills, work history, education, projects,
                    or other details present in the resume.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.info("Upload a PDF using the sidebar to populate the candidate dashboard and enable the chatbot.")

else:
    # -----------------------------------------------------------------
    # 8. Dashboard and chatbot tabs
    # -----------------------------------------------------------------

    dashboard_tab, chat_tab = st.tabs(["✦  Resume dashboard", "✧  AI assistant"])

    with dashboard_tab:
        render_resume_dashboard(st.session_state.resume)

        with st.expander("View extracted resume JSON"):
            st.json(st.session_state.resume)

    with chat_tab:
        st.markdown("### Ask the candidate's resume")
        st.caption(
            "Answers are generated from the currently uploaded resume. "
            "If a detail is missing, the assistant should say so."
        )

        suggested_questions = [
            "What are the candidate's strongest technical skills?",
            "Summarize the candidate's work experience.",
            "What projects has the candidate worked on?",
            "What is the candidate's educational background?",
            "Does the candidate have experience with Python?",
            "Which skills are mentioned in the work experience?",
        ]

        st.markdown("**Suggested questions**")
        suggestion_cols = st.columns(2)

        for index, question in enumerate(suggested_questions):
            with suggestion_cols[index % 2]:
                if st.button(
                    question,
                    key=f"suggestion_{index}",
                    use_container_width=True,
                ):
                    st.session_state.pending_question = question

        st.divider()

        # Render previous messages from Streamlit session state.
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        # A suggested question is processed on the next rerun.
        pending_question = st.session_state.pop("pending_question", None)
        user_question = st.chat_input("Ask something about this resume...")

        question_to_send = pending_question or user_question

        if question_to_send:
            # Add the user's question to visible chat history.
            st.session_state.messages.append(
                {"role": "user", "content": question_to_send}
            )

            with st.chat_message("user"):
                st.markdown(question_to_send)

            # Ask the backend to generate a grounded answer.
            with st.chat_message("assistant"):
                with st.spinner("Reviewing the resume..."):
                    try:
                        answer = send_question(
                            st.session_state.session_id,
                            question_to_send,
                        )
                        st.markdown(answer)
                        st.session_state.messages.append(
                            {"role": "assistant", "content": answer}
                        )
                    except requests.RequestException:
                        answer = (
                            "I couldn't connect to the backend. "
                            "Please check the backend service and try again."
                        )
                        st.error(answer)
                        st.session_state.messages.append(
                            {"role": "assistant", "content": answer}
                        )
                    except Exception as exc:
                        answer = f"Something went wrong: {exc}"
                        st.error(answer)
                        st.session_state.messages.append(
                            {"role": "assistant", "content": answer}
                        )

            # Rerun to display the completed conversation in order.
            st.rerun()

        if st.session_state.messages:
            if st.button("Clear chat history"):
                st.session_state.messages = []
                st.rerun()
