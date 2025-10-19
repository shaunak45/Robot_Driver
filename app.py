from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import asyncio
import os

from automation_core import run_automation, run_automation_wrapper

app = FastAPI(title="Web Automation API with UI", version="1.0")

# Serve static HTML (frontend)
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/", response_class=HTMLResponse)
async def home():
    """Serve the frontend HTML page."""
    return FileResponse("static/index.html")


@app.post("/run")
async def run_task(request: Request):
    """API endpoint to trigger the automation task."""
    data = await request.json()
    url = data.get("url")
    goal = data.get("goal")

    if not url or not goal:
        return {"error": "Please provide both 'url' and 'goal'."}
    
    result = {}
    result = await run_automation_wrapper(url, goal)
    return result
