"""REST layer only. Business logic lives in skills.py and the skill scripts."""
import re
from fastapi import File, Form, HTTPException, UploadFile
from fastapi_offline import FastAPIOffline
from . import skills

app = FastAPIOffline(title="Offline Skills API")
MAX_BYTES = 10 * 1024 * 1024


@app.get("/api/skills")
def list_skills():
    return [{k: s[k] for k in ("id", "name", "description")} for s in skills.discover().values()]


@app.post("/api/run/{skill_id}")
def run_skill(skill_id: str,
              file: UploadFile = File(...),
              date_col: str = Form(...),
              value_col: str = Form(...),
              window: int = Form(14, ge=5, le=90),
              threshold: float = Form(3.5, gt=0)):
    skill = skills.discover().get(skill_id)
    if not skill:
        raise HTTPException(404, "Unknown skill")
    data = file.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "File is larger than 10 MB")
    try:
        return skills.run(skill, data, {"date_col": date_col, "value_col": value_col,
                                        "window": window, "threshold": threshold})
    except Exception as exc:
        raise HTTPException(400, str(exc))


@app.get("/api/runs/{run_id}/analysis")
def analysis(run_id: str):
    if not re.fullmatch(r"\d{8}-\d{6}-[0-9a-f]{6}", run_id):
        raise HTTPException(400, "Bad run id")
    path = skills.RUNS_DIR / run_id / "analysis.md"
    return {"text": path.read_text(encoding="utf-8") if path.exists() else None}
