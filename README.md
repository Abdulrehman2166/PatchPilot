# PatchPilot

PatchPilot is a complete multi-tenant AI-assisted software testing and bug-fixing platform. It runs pytest in a temporary sandbox, parses failures, locates the responsible Python function, asks a configured LLM for a corrected function, validates and diffs the patch, re-runs tests, and keeps final apply/rollback under human control.

## Features

- Streamlit landing, authentication, public information, and role dashboards
- bcrypt passwords and session-based authentication
- Super admin, company admin, and developer role separation
- Strict company-scoped projects, users, patches, runs, and chat
- Isolated pytest execution with timeout and restricted environment
- Gemini, OpenAI, and deterministic offline MockLLM providers
- AST traceback and function-location support
- Unified and side-by-side patch diffs
- Approval, rejection, snapshot, rollback, and optional auto-apply
- Company-private PilotChat indexing and TF-IDF retrieval
- Activity logs, analytics, CSV exports, contact inbox, and employee/project management

## Architecture

```text
Streamlit UI
  ├── Public pages
  ├── Login and role dashboards
  ├── Agent Live
  ├── Patch & Code Control
  └── PilotChat
          │
          ▼
PatchPilot core
  ├── SQLAlchemy + SQLite
  ├── Authentication and role/tenant helpers
  ├── Temp pytest sandbox runner
  ├── AST parser/locator
  ├── Mock/Gemini/OpenAI LLM providers
  └── Patch validator/diff/snapshot
```

## Setup

Python 3.10 or newer is supported. On a normal laptop:

```powershell
cd "C:\Users\ma\OneDrive\Documents\5th sem\Projects\AI\patchpilot"
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python -m streamlit run app.py
```

Open `http://localhost:8501`.

For an easier clean launch, use:

```powershell
.\run_patchpilot.bat
```

The launcher checks for an available port automatically and prints the selected URL.
To request a specific port:

```powershell
.\run_patchpilot.bat 8510
```

The default `.env.example` uses offline mock mode:

```text
LLM_PROVIDER=mock
```

For Gemini or OpenAI, set `LLM_PROVIDER=gemini` or `LLM_PROVIDER=openai` and provide the matching API key.

AI capabilities include:

- Provider selection for MockLLM, Gemini, and OpenAI
- Automatic retry and offline fallback
- Estimated token usage
- Patch risk analysis
- AST source/line localization
- RAG-style company code retrieval
- One-click approval and snapshot rollback

## Demo credentials

Demo-only credentials:

| Role | Email | Password |
|---|---|---|
| Super Admin | `admin@patchpilot.com` | `Admin@123` |
| Company Admin | `admin@demotech.com` | `Admin@123` |
| Developer | `dev@demotech.com` | `Developer@123` |

Joining DemoTech with the registration form uses invite code `DEMOTECH2026`.

## Run the demo agent

1. Sign in as `dev@demotech.com`.
2. Open **Developer** and select **Calculator Demo**.
3. Open **Agent Live** and click **Run Self-Healing Agent**.
4. Watch the three seeded bugs be detected and repaired.
5. Open **Patch Control**, approve a patch, and test rollback.

The demo starts with:

- wrong `subtract` operand order
- `divide` raising `ZeroDivisionError` instead of `ValueError`
- `average` dividing by the wrong count

CLI verification:

```powershell
python -c "from core.database import SessionLocal; from core.models import Project,User; from agent.loop import heal; db=SessionLocal(); p=db.query(Project).filter_by(name='Calculator Demo').first(); u=db.query(User).filter_by(email='dev@demotech.com').first(); print(list(heal(p,u,max_iterations=3,auto_apply=False)))"
python -m pytest -q
```

## Proposal feature mapping

| Proposal feature | Implementation |
|---|---|
| Landing page | `app.py`, Home page |
| About Us | `pages/2_About_Us.py` |
| Contact Us | `pages/3_Contact_Us.py` |
| FAQs | `pages/4_FAQs.py` |
| Login/Register | `pages/5_Login_Register.py` |
| Super Admin | `pages/6_Super_Admin.py` |
| Company Admin | `pages/7_Company_Admin.py` |
| Developer | `pages/8_Developer.py` |
| Agent Live | `pages/9_Agent_Live.py` |
| Patch Control | `pages/10_Patch_Control.py` |
| PilotChat | `pages/11_PilotChat.py` |
| Multi-company isolation | `core/tenancy.py` |
| Test execution | `agent/runner.py` |
| Failure analysis | `agent/parser.py`, `agent/locator.py` |
| LLM patching | `agent/llm_client.py`, `agent/prompts.py` |
| Approval/rollback | `agent/patcher.py`, Patch Control |
