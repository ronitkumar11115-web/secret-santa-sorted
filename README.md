# Secret Santa, Sorted

A zero-leak Secret Santa generator with exclusion rules and safe late-dropout patching, backed by **FastAPI** and **Amazon DynamoDB** (`boto3`, running locally via `moto` so anyone can demo it with zero cloud setup).

## Features
- **Exclusion-aware draws** — Guarantees no self-matches and respects blocked pairs (e.g., partners or roommates).
- **Zero-leak reveals** — `GET /match/{group_id}/{user}` returns only that participant's assigned receiver.
- **Safe dropout patching** — Reassigns the chain around a participant who drops out without redrawing the entire group.
- **DynamoDB persistence** — Uses real `boto3` DynamoDB calls, emulated locally with `moto` (zero Docker or AWS billing required).

## Project Structure
```text
secret-santa-sorted/
├── backend/
│   ├── api.py          # FastAPI server + DynamoDB (boto3 / moto)
│   └── draw.py         # Core draw & dropout-patching logic
├── frontend/
│   └── index.html      # Single-page web UI
├── requirements.txt
└── README.md
```

## Quick Start (Windows / PowerShell)

1. **Install dependencies:**
   ```powershell
   py -m pip install -r requirements.txt
   ```

2. **Start the backend API:**
   ```powershell
   cd backend
   py -m uvicorn api:app --reload
   ```
   The API docs will be available at `http://127.0.0.1:8000/docs`.

3. **Open the frontend:**
   Double-click `frontend/index.html` to open it in your browser, then:
   - Click **Run Secret Santa Draw**
   - Enter a participant name under **Check Your Match** and click **Reveal Only My Match**
   - Enter a name under **Handle a Late Dropout** and click **Patch Draw Safely**

## API Endpoints
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/draw` | Generate a new Secret Santa draw and save it to DynamoDB |
| `GET` | `/match/{group_id}/{user}` | Return only the specified user's receiver |
| `POST` | `/dropout` | Safely patch the draw after a participant drops out |