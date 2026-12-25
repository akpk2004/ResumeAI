<<<<<<< HEAD
# ResumeAI — Streamlit + FastAPI + Groq

A dark-themed AI resume parser and recruiter chatbot.

## Features

- Upload a PDF resume from the Streamlit sidebar.
- Extract PDF text with PyPDF.
- Parse candidate details into structured Pydantic models using Groq.
- View a candidate dashboard: contact details, skills, experience, education, projects and certifications.
- Ask questions about the parsed resume.
- Use suggested recruiter questions.
- Keep chat history during the current Streamlit session.
- Create separate backend resume sessions for different uploads.

## Architecture

```text
Browser
  |
  v
Streamlit frontend
  |
  | HTTP requests
  v
FastAPI backend
  |             |
  v             v
PyPDF         Groq API
  |
  v
Structured Resume (Pydantic)
  |
  v
Grounded question answering
```

## Project structure

```text
resumeai_streamlit/
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── app.py
│   ├── requirements.txt
│   └── .streamlit/
│       └── config.toml
├── render.yaml
├── .gitignore
└── README.md
```

## 1. Requirements

- Python 3.10 or newer
- A Groq API key
- Git
- A text-based PDF resume for testing

## 2. Run locally

Open two terminals from the project root.

### Terminal A — FastAPI backend

```bash
cd backend
python -m venv .venv
```

Activate the environment:

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install backend packages:

```bash
pip install -r requirements.txt
```

Create a `.env` file in the `backend` directory using `.env.example` as a template:

```env
GROQ_API_KEY=your_real_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
MAX_UPLOAD_MB=10
```

Start the API:

```bash
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Check:

- API: http://127.0.0.1:8000/
- Health: http://127.0.0.1:8000/health
- Swagger docs: http://127.0.0.1:8000/docs

### Terminal B — Streamlit frontend

From the project root:

```bash
cd frontend
python -m venv .venv
```

Activate the environment using the same Windows or macOS/Linux command above.

Install frontend packages:

```bash
pip install -r requirements.txt
```

The local frontend defaults to:

```text
http://127.0.0.1:8000
```

Run Streamlit:

```bash
streamlit run app.py
```

Streamlit will print the local URL, normally http://localhost:8501.

## 3. Deploy the backend to Render

1. Push this project to a GitHub repository.
2. In Render, create a new Blueprint deployment and select the repository containing `render.yaml`.
3. Render reads `render.yaml` and creates the API service.
4. In the Render service environment settings, add `GROQ_API_KEY` with your actual key.
5. Deploy and wait for the service to become live.
6. Test `https://YOUR-BACKEND.onrender.com/health`.

The backend service uses:
- Root directory: `backend`
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
- Health check: `/health`

If you create the Render service manually instead of using the Blueprint, use those same settings.

## 4. Deploy the frontend to Streamlit Community Cloud

1. Ensure `frontend/app.py`, `frontend/requirements.txt`, and `frontend/.streamlit/config.toml` are pushed to GitHub.
2. Open Streamlit Community Cloud and create a new app.
3. Select your repository and branch.
4. Set the app's main file path to `frontend/app.py`.
5. In the app's Settings → Secrets, add:

```toml
BACKEND_URL = "https://YOUR-BACKEND.onrender.com"
```

6. Deploy the app.

The frontend reads `BACKEND_URL` from Streamlit secrets. For local development, it defaults to `http://127.0.0.1:8000`.

## 5. API reference

### `GET /`
Checks that the API is responding.

### `GET /health`
Returns service health and whether a Groq key is configured.

### `POST /resumes`
Multipart form upload. Form field name: `file`.

Returns a unique `session_id` and parsed resume data.

### `GET /resumes/{session_id}`
Returns the parsed resume associated with the session.

### `POST /chat`
JSON body:

```json
{
  "session_id": "returned-session-id",
  "question": "What are the candidate's Python skills?"
}
```

### `DELETE /resumes/{session_id}`
Deletes the in-memory session.

## Important limitations before production

- **In-memory sessions:** Resume data is stored in the backend process memory. It is lost when the service restarts, and it is not shared across multiple backend workers or instances. Use Redis or a database for persistent, scalable sessions.
- **Single active candidate in each browser session:** The frontend keeps one active candidate at a time. Uploading another resume replaces the active candidate in that Streamlit session.
- **Chat history:** Chat history is kept in Streamlit session state. It is not persisted across browser sessions or devices.
- **Scanned PDFs:** PyPDF extracts embedded text. Scanned/image-only PDFs need OCR, which is not included.
- **LLM accuracy:** JSON mode and Pydantic validation improve structure, but do not guarantee factual extraction. Review parsed information before making hiring decisions.
- **Privacy:** Resumes contain personal information. Obtain permission before processing them, avoid logging resume contents, and establish retention/deletion policies. Review Groq's current data-handling terms before using real candidate data.
- **API protection:** This starter project does not implement user authentication, rate limiting, or per-user authorization. Add these before exposing it to the public.
- **Cold starts:** Free hosting tiers may sleep when idle. The first request after inactivity may take longer.
=======
# ResumeAI
Chatbot that extract meaningful insights from your resume by parsing it and letting the recruiter know more about the candidate.
>>>>>>> b0f9a8516dcc81e15fea87b6b468ff056cd92fee
