# AI Content Generator — FastAPI + Gemini

## Setup & Run (3 steps)

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the server
```bash
uvicorn main:app --reload
```

### 3. Open in browser
```
http://localhost:8000
```

---

## Get a FREE Gemini API Key
1. Go to https://aistudio.google.com/app/apikey
2. Sign in with Google
3. Click "Create API Key"
4. Paste it into the app — done!

---

## API Usage

### POST /generate
```json
{
  "topic": "The future of AI agents",
  "output_type": "blog,linkedin,summary",
  "api_key": "AIza..."
}
```

### Response
```json
{
  "blog": "...",
  "linkedin": "... or null",
  "summary": "... or null"
}
```

### output_type options
- `blog` — blog only
- `blog,linkedin` — blog + LinkedIn post
- `blog,summary` — blog + summary
- `blog,linkedin,summary` — all three

### GET /health
```json
{ "status": "ok" }
```
