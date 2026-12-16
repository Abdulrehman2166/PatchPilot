# PatchPilot 5-Minute Viva Demo

## 1. Login as developer (30 seconds)

Open `http://localhost:8501`, sign in with `dev@demotech.com` and `Developer@123`, then open **Developer**.

## 2. Run the demo agent (90 seconds)

Select **Calculator Demo** and open **Agent Live**. Click **Run Self-Healing Agent**.

Point out:

- Tests run in an isolated sandbox.
- Three seeded failures are identified.
- Each function is located using AST and traceback context.
- MockLLM generates deterministic fixes offline.
- Patches are validated before use.
- Verification re-runs pytest and reaches green.

## 3. Approve and rollback (60 seconds)

Open **Patch Control**. Select a pending patch and show the side-by-side and unified diffs. Approve it, then use **Rollback** to restore the exact snapshot.

## 4. Ask PilotChat (60 seconds)

Open **PilotChat** and ask: "Why does divide fail on zero and how should it be fixed?"

Explain that PilotChat indexes only the DemoTech project files, retrieves relevant source chunks, and includes the latest test failure.

## 5. Show company admin and super admin (60 seconds)

Sign out and sign in as `admin@demotech.com` / `Admin@123` to show employee management, project creation, project access, invite code, and auto-apply.

Then sign in as `admin@patchpilot.com` / `Admin@123` to show platform metrics, company/user controls, contact inbox, activity logs, and analytics.
