# Offline Skills POC

Streamlit UI -> FastAPI -> skill script -> prompt.md -> Copilot Chat -> analysis.md -> UI

## Offline install
On a connected machine (match your office Python version; example: Windows, 3.11):

    pip download -r requirements.txt -d wheels --platform win_amd64 --python-version 3.11 --only-binary=:all:

Copy `wheels/` into this folder through your approved transfer process, then:

    python -m venv .venv
    .venv\Scripts\activate
    pip install --no-index --find-links wheels -r requirements.txt

If you have an internal package mirror, plain `pip install -r requirements.txt` is enough.

## Run (two terminals, both from this folder, venv active)

    python -m uvicorn backend.main:app --port 8000
    python -m streamlit run ui/app.py

API docs: http://127.0.0.1:8000/docs

## Try it
1. Upload `sample_data/transactions.csv` (synthetic; spike on 2026-02-10, drop on 2026-03-12).
2. Pick `date` and `txn_count`, then Run.
3. In Copilot Chat (Agent mode), send the line shown in the UI and allow the file write.
4. Click "Load analysis".

Use synthetic or masked data until InfoSec approves real data: Copilot receives what is in prompt.md.

## Add a skill
Create `.github/skills/<name>/SKILL.md` and `scripts/detect.py`. In this POC every script must accept
the same arguments as the sample and write the same JSON keys.
