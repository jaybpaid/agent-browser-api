# Agent Browser API

**Fast browser automation API** powered by [Vercel's agent-browser](https://github.com/vercel-labs/agent-browser).

## Why This Wins

| Feature | Traditional | Agent Browser API |
|---------|-----------|------------------|
| Speed | Slow startup | **Instant** (Rust binary) |
| Resource | Heavy | **Lightweight** |
| AI Integration | Manual | **Native accessibility tree** |
| CDP Required | Yes | **No** (handles internally) |
| Chrome Download | Manual | **Auto-detected** |

## API Endpoints

### POST /scrape
Scrape a URL and get accessibility tree:
```json
{
  "url": "https://example.com",
  "task": "Get main content"
}
```

### POST /scrape/content
Get raw text content:
```json
{
  "url": "https://example.com"
}
```

### POST /screenshot
Take a screenshot:
```
POST /screenshot?url=https://example.com&full=true
```

### POST /click
Click an element by selector or ref:
```json
{
  "selector": "#submit-button"
}
```

## Deployment

### Railway (Recommended)
```bash
npm install -g railway
railway login
railway init
railway deploy
```

### Docker
```bash
docker build -t agent-browser-api .
docker run -p 8000:8000 agent-browser-api
```

### Standalone
```bash
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000
```

## Requirements

- `agent-browser` CLI installed
- Chrome/Chromium (auto-downloaded)

## Powered By

- [Vercel agent-browser](https://github.com/vercel-labs/agent-browser) - Native Rust browser automation
- FastAPI - Modern Python API framework

---

*Built with ❤️ using agent-browser*