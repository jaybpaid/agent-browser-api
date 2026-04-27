"""
Agent Browser API - Vercel's agent-browser for web scraping
Fast, reliable browser automation powered by agent-browser CLI.
"""
import os
import asyncio
import json
import subprocess
from typing import List, Optional
from datetime import datetime

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(
    title="Agent Browser API",
    description="Fast browser automation using Vercel's agent-browser",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ScrapeRequest(BaseModel):
    url: str = Field(..., description="URL to scrape")
    task: str = Field(
        default="Get the main content from this page",
        description="What to extract from the page"
    )

class ElementRequest(BaseModel):
    selector: str = Field(..., description="CSS selector or ref")

# Storage
browser_sessions = {}

def run_agent(cmd: List[str], timeout: int = 30) -> dict:
    """Run agent-browser command and return output."""
    try:
        result = subprocess.run(
            ["agent-browser"] + cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return {
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode,
            "success": result.returncode == 0,
        }
    except subprocess.TimeoutExpired:
        return {"error": "Command timed out", "success": False}
    except Exception as e:
        return {"error": str(e), "success": False}

@app.get("/")
async def root():
    return {
        "service": "Agent Browser API",
        "version": "1.0.0",
        "status": "active",
        "docs": "/docs",
    }

@app.get("/health")
async def health():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.post("/scrape")
async def scrape(request: ScrapeRequest):
    """Scrape a URL using agent-browser."""
    # Open page
    open_result = run_agent(["open", request.url])
    if not open_result["success"]:
        raise HTTPException(status_code=500, detail=f"Failed to open page: {open_result.get('stderr')}")
    
    # Get accessibility snapshot
    snapshot_result = run_agent(["snapshot"])
    
    if not snapshot_result["success"]:
        raise HTTPException(status_code=500, detail="Failed to get snapshot")
    
    return {
        "success": True,
        "url": request.url,
        "snapshot": snapshot_result["stdout"],
    }

@app.post("/scrape/content")
async def scrape_content(request: ScrapeRequest):
    """Scrape page content."""
    # Open page
    run_agent(["open", request.url])
    
    # Get page title
    title_result = run_agent(["get", "title"])
    
    # Get all text
    text_result = run_agent(["eval", "document.body.innerText"])
    
    return {
        "success": True,
        "url": request.url,
        "title": title_result.get("stdout", "").strip() if title_result.get("success") else "",
        "content": text_result.get("stdout", "")[:50000],
    }

@app.post("/click")
async def click(request: ElementRequest):
    """Click an element."""
    result = run_agent(["click", request.selector])
    return {"success": result["success"], "output": result.get("stdout", "")}

@app.post("/fill")
async def fill(request: ElementRequest):
    """Fill an input."""
    # Note: This needs a separate field for value
    return {"success": False, "error": "Use /fill endpoint with value field"}

@app.post("/screenshot")
async def screenshot(url: str, full: bool = False):
    """Take a screenshot."""
    path = f"/tmp/screenshot_{datetime.now().timestamp()}.png"
    
    run_agent(["open", url])
    
    cmd = ["screenshot", path]
    if full:
        cmd.append("--full")
    
    result = run_agent(cmd)
    
    if result["success"]:
        return {
            "success": True,
            "path": path,
            "exists": os.path.exists(path),
        }
    
    raise HTTPException(status_code=500, detail="Screenshot failed")

@app.post("/close")
async def close():
    """Close the browser."""
    result = run_agent(["close"])
    return {"success": result["success"]}

@app.get("/snapshot")
async def snapshot():
    """Get current page snapshot."""
    result = run_agent(["snapshot"])
    return {"snapshot": result.get("stdout", ""), "success": result["success"]}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 8000)))