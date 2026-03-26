# SecureAI Data Intelligence Hub

SecureAI Data Intelligence Hub is a full-stack security analysis project that inspects text, logs, SQL snippets, chat transcripts, and file content for sensitive data and threat indicators.

## Architecture Overview

- Backend (`FastAPI`): modular pipeline for validation, parsing, hybrid detection, log anomaly analysis, risk scoring, policy decisions, and deterministic AI-style insights.
- Frontend (`Next.js App Router`, TypeScript): interactive dashboard with multi-input analysis controls, drag-and-drop file upload, risk visualization, and highlighted log viewer.
- Sample data: realistic suspicious auth log for testing and demos.

Backend analysis flow:
1. Validate and sanitize input (`input_validation`, `text_utils`).
2. Parse lines/terms (`parsing_engine`).
3. Run hybrid regex detections (`detection_layer`).
4. Add log anomaly signals (`log_analysis`).
5. Compute weighted risk score + severity (`risk_evaluator`).
6. Generate deterministic contextual insights (`ai_insight`).
7. Apply masking/block policy decisions (`policy_handler`).

## Folder Structure

```text
Logix/
  backend/
    .env.example
    requirements.txt
    app/
      __init__.py
      main.py
      config.py
      schemas/
        __init__.py
        analyze.py
      modules/
        __init__.py
        input_validation.py
        parsing_engine.py
        detection_layer.py
        log_analysis.py
        ai_insight.py
        risk_evaluator.py
        policy_handler.py
      utils/
        __init__.py
        masking.py
        text_utils.py
  frontend/
    package.json
    tsconfig.json
    next.config.js
    next-env.d.ts
    src/
      app/
        layout.tsx
        page.tsx
        globals.css
      components/
        InputPanel.tsx
        ResultDashboard.tsx
        LogViewer.tsx
      lib/
        types.ts
        api.ts
  samples/
    logs/
      suspicious-auth.log
```

## Backend Setup

1. Create a virtual environment and activate it.
2. Install dependencies:

```bash
cd backend
pip install -r requirements.txt
```

3. Copy env template and adjust values if needed:

```bash
copy .env.example .env
```

4. Start the API:

```bash
uvicorn app.main:app --reload --port 8000
```

Notes:
- CORS is enabled using `ALLOWED_ORIGINS`.
- SlowAPI rate limiting is enabled only when installed and `ENABLE_RATE_LIMIT=true`.

### Run Backend Tests

```bash
cd backend
pytest -q
```

The test suite validates suspicious log detection, SQL injection hinting, masking policy behavior, and request validation.

## Frontend Setup

1. Install dependencies:

```bash
cd frontend
npm install
```

2. Optionally set backend URL:

```bash
set NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

3. Run the app:

```bash
npm run dev
```

4. Open `http://localhost:3000`.

## API Request and Response Example

Endpoint: `POST /analyze`

Request:

```json
{
  "input_type": "log",
  "content": "username=ops_admin password=P@ssw0rd123 from 10.0.0.8",
  "options": {
    "masking": true,
    "strict_mode": true,
    "log_focus": true
  }
}
```

Response:

```json
{
  "overview": "Analysis for log input found 3 notable signals. Top indicators: password (1), ip_address (1), repeated_failures (1).",
  "detected_items": [
    {
      "category": "password",
      "match": "password=P@ssw0rd123",
      "severity": "Critical",
      "line": 1,
      "confidence": 0.98,
      "details": "Password-like credential exposed."
    }
  ],
  "risk_score": 93,
  "severity": "Critical",
  "recommended_action": "Block transmission, quarantine payload, and trigger incident response workflow.",
  "insights": [
    "Credential exposure was detected; rotate affected credentials immediately.",
    "Risk distribution by severity: Low=1, Medium=0, High=0, Critical=1."
  ],
  "policy": {
    "masked": true,
    "blocked": true,
    "reason": "High-confidence critical exposure detected. Content should be blocked."
  }
}
```

## Sample Test Scenarios

1. Log anomaly scenario
- Use `samples/logs/suspicious-auth.log` with `input_type=log` and `log_focus=true`.
- Expected: repeated failures, repeated IP, debug exposure, token leak, stack trace, credential findings.

2. SQL injection indicator
- Input contains `UNION SELECT` or `OR 1=1 --`.
- Expected: `sql_injection_hint` with elevated risk.

3. Normal low-risk note
- Input contains plain text without secrets.
- Expected: low score and non-blocking policy.

4. Hardcoded key detection
- Include values like `AKIA...` or `ghp_...`.
- Expected: high severity for secret exposure.

## Deployment Guidance

- Backend can run behind Gunicorn/Uvicorn workers in a containerized environment.
- Frontend can be deployed on Vercel, Netlify, or any Node hosting platform.
- Consider Docker for unified deployment with reverse proxy routing (`/` to frontend, `/analyze` to backend).
- For production, tighten CORS origins, add authentication, and centralize audit logging.

### Frontend on Netlify (recommended setup)

1. Push this project to a GitHub repository (see notes below).
2. In Netlify, create a new site from that GitHub repo.
3. When prompted, set:
  - **Base directory**: `frontend`
  - **Build command**: `npm run build`
  - **Publish directory**: `.next`
4. In Netlify **Site settings → Environment variables**, add the values from `frontend/.env.example`:
  - `NEXT_PUBLIC_FIREBASE_API_KEY`
  - `NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN`
  - `NEXT_PUBLIC_FIREBASE_PROJECT_ID`
  - `NEXT_PUBLIC_FIREBASE_STORAGE_BUCKET`
  - `NEXT_PUBLIC_FIREBASE_MESSAGING_SENDER_ID`
  - `NEXT_PUBLIC_FIREBASE_APP_ID`
  - `NEXT_PUBLIC_FIREBASE_MEASUREMENT_ID`
  - `NEXT_PUBLIC_API_BASE_URL` (point this at your deployed FastAPI API URL)

**Important:** never commit `.env` or `.env.local` files. They are already ignored via `.gitignore`; keep secrets only in your Netlify environment and local dev env.

### GitHub repository notes

If you want this project in a standalone GitHub repo:

1. From the project root (`Logix/`), initialize git, add files, and commit:

  ```bash
  git init
  git add .
  git commit -m "Initial commit: Krypsen Ai full stack"
  ```

2. Create a new empty repository on GitHub (for example `krypsen-ai`).
3. Follow the GitHub instructions, typically:

  ```bash
  git branch -M main
  git remote add origin https://github.com/<your-username>/krypsen-ai.git
  git push -u origin main
  ```

Once pushed, you can connect that GitHub repo to Netlify as described above.
