#!/usr/bin/env python3

import json
import os
import threading
import webbrowser
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
import uvicorn

app = FastAPI()

STATE_FILE = os.path.expanduser("~/board_state.json")

# Initial default state with explicit coordinates and agent notes
default_state = {
    "mode": "football",
    "agent_notes": "Spatial memory initialized. Awaiting tactical positioning.",
    "items": [
        {"id": "1", "label": "GK", "x": 50, "y": 85, "note": "Goalie holding center line"},
        {"id": "2", "label": "RB", "x": 80, "y": 60, "note": "Right back holding flank"},
        {"id": "3", "label": "LB", "x": 20, "y": 60, "note": "Left back holding flank"},
        {"id": "6", "label": "CDM", "x": 50, "y": 50, "note": "Central defensive pivot"},
        {"id": "9", "label": "ST", "x": 50, "y": 20, "note": "Striker pressing high"}
    ]
}

# Reset to blank/default state on every startup
with open(STATE_FILE, "w") as f:
    json.dump(default_state, f, indent=2)

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Agent Spatial Memory Bridge</title>
<style>
  :root {
    --bg: #090d16;
    --fg: #e2e8f0;
    --muted: #94a3b8;
    --accent: #3b82f6;
    --border: #1e293b;
    --card: #111827;
  }
  body {
    background: var(--bg);
    color: var(--fg);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    margin: 0;
    padding: 20px;
    display: flex;
    flex-direction: column;
    align-items: center;
    min-height: 100vh;
    box-sizing: border-box;
  }
  .app-container {
    width: 100%;
    max-width: 900px;
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 20px;
    box-shadow: 0 12px 30px -10px rgba(0, 0, 0, 0.6);
    display: flex;
    flex-direction: column;
    gap: 16px;
  }
  .header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid var(--border);
    padding-bottom: 12px;
  }
  h1 { margin: 0; font-size: 18px; color: #fff; display: flex; align-items: center; gap: 8px; }
  .controls {
    display: flex;
    gap: 10px;
    align-items: center;
  }
  select, button {
    background: #0f172a;
    border: 1px solid var(--border);
    color: var(--fg);
    padding: 6px 12px;
    border-radius: 6px;
    cursor: pointer;
    font-size: 13px;
  }
  select:hover, button:hover { border-color: var(--accent); }
  
  .workspace {
    display: grid;
    grid-template-columns: 1fr 280px;
    gap: 16px;
  }
  @media (max-width: 768px) {
    .workspace { grid-template-columns: 1fr; }
  }

  .canvas-container {
    position: relative;
    width: 100%;
    height: 420px;
    border-radius: 8px;
    overflow: hidden;
    border: 2px solid var(--border);
    background-size: cover;
  }
  /* Background themes with subtle coordinate grid lines */
  .bg-football { 
    background: linear-gradient(135deg, #14532d 0%, #166534 100%);
    background-image: linear-gradient(to right, rgba(255,255,255,0.07) 1px, transparent 1px),
                      linear-gradient(to bottom, rgba(255,255,255,0.07) 1px, transparent 1px);
    background-size: 40px 40px;
  }
  .bg-basketball { 
    background: linear-gradient(135deg, #7c2d12 0%, #9a3412 100%);
    background-image: linear-gradient(to right, rgba(255,255,255,0.07) 1px, transparent 1px),
                      linear-gradient(to bottom, rgba(255,255,255,0.07) 1px, transparent 1px);
    background-size: 40px 40px;
  }
  .bg-chess { 
    background: #1e293b;
    background-image: linear-gradient(to right, rgba(255,255,255,0.05) 1px, transparent 1px),
                      linear-gradient(to bottom, rgba(255,255,255,0.05) 1px, transparent 1px);
    background-size: 50px 50px;
  }
  .bg-canvas { 
    background: #0f172a;
    background-image: linear-gradient(to right, rgba(255,255,255,0.05) 1px, transparent 1px),
                      linear-gradient(to bottom, rgba(255,255,255,0.05) 1px, transparent 1px);
    background-size: 40px 40px;
  }

  .draggable-item {
    position: absolute;
    width: 42px;
    height: 42px;
    border-radius: 50%;
    background: var(--accent);
    color: white;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    font-weight: bold;
    font-size: 13px;
    cursor: grab;
    user-select: none;
    box-shadow: 0 4px 10px rgba(0,0,0,0.4);
    transform: translate(-50%, -50%);
    transition: scale 0.1s, border-color 0.2s;
    border: 2px solid rgba(255,255,255,0.3);
  }
  .draggable-item:active { cursor: grabbing; scale: 1.1; border-color: #fff; }
  .draggable-item .coord-badge {
    position: absolute;
    bottom: -16px;
    background: rgba(0,0,0,0.8);
    color: #93c5fd;
    font-size: 9px;
    padding: 1px 4px;
    border-radius: 4px;
    white-space: nowrap;
  }

  .sidebar {
    background: #0f172a;
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 12px;
    display: flex;
    flex-direction: column;
    gap: 12px;
    max-height: 420px;
    overflow-y: auto;
  }
  .sidebar h3 { margin: 0 0 4px 0; font-size: 14px; color: #93c5fd; }
  .agent-note-box {
    background: rgba(59, 130, 246, 0.1);
    border: 1px solid rgba(59, 130, 246, 0.3);
    border-radius: 6px;
    padding: 8px;
    font-size: 12px;
    line-height: 1.4;
    color: #cbd5e1;
  }
  .item-list {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .item-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 6px 8px;
    font-size: 11px;
    display: flex;
    flex-direction: column;
    gap: 2px;
  }
  .item-card-header {
    display: flex;
    justify-content: space-between;
    font-weight: bold;
    color: #fff;
  }
  .status-bar {
    font-size: 11px;
    color: var(--muted);
    display: flex;
    justify-content: space-between;
    border-top: 1px solid var(--border);
    padding-top: 10px;
  }
</style>
</head>
<body>

<div class="app-container">
  <div class="header">
    <h1>🧠 Agent Spatial Memory & Visual Bridge</h1>
    <div class="controls">
      <select id="mode-select" onchange="changeMode(this.value)">
        <option value="football">Football Pitch</option>
        <option value="basketball">Basketball Court</option>
        <option value="chess">Chessboard</option>
        <option value="canvas">Free Diagram</option>
      </select>
      <button onclick="resetState()">Reset Slate</button>
    </div>
  </div>

  <div class="workspace">
    <div class="canvas-container bg-football" id="canvas">
      <!-- Items rendered dynamically -->
    </div>

    <div class="sidebar">
      <h3>🤖 Agent Memory & Telemetry</h3>
      <div class="agent-note-box" id="agent-notes">
        Loading agent spatial state...
      </div>

      <h3>📍 Live Coordinates</h3>
      <div class="item-list" id="item-telemetry">
        <!-- Telemetry cards -->
      </div>
    </div>
  </div>

  <div class="status-bar">
    <span id="sync-status">Status: Synchronized (Live X/Y tracking active)</span>
    <span>💡 Agent reads exact % coordinates instantly on drag</span>
  </div>
</div>

<script>
  let currentState = { mode: 'football', agent_notes: '', items: [] };

  async function fetchState() {
    try {
      const res = await fetch('/state');
      currentState = await res.json();
      render();
    } catch(e) {
      document.getElementById('sync-status').innerText = 'Status: Sync connection error';
    }
  }

  async function updateState(newState) {
    await fetch('/state', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(newState)
    });
    currentState = newState;
    render();
  }

  function render() {
    const canvas = document.getElementById('canvas');
    canvas.className = 'canvas-container bg-' + currentState.mode;
    canvas.innerHTML = '';

    // Render agent notes
    document.getElementById('agent-notes').innerText = currentState.agent_notes || 'No notes from agent.';

    let telemetryHtml = '';

    currentState.items.forEach(item => {
      // Render draggable token on canvas
      const el = document.createElement('div');
      el.className = 'draggable-item';
      el.style.left = item.x + '%';
      el.style.top = item.y + '%';
      el.innerHTML = `<span>${item.label}</span><span class="coord-badge">${Math.round(item.x)},${Math.round(item.y)}</span>`;
      
      // Dragging logic with live coordinate calculation
      el.onmousedown = (e) => {
        e.preventDefault();
        const rect = canvas.getBoundingClientRect();
        
        function onMouseMove(moveEvent) {
          let x = ((moveEvent.clientX - rect.left) / rect.width) * 100;
          let y = ((moveEvent.clientY - rect.top) / rect.height) * 100;
          item.x = Math.max(5, Math.min(95, Math.round(x * 10) / 10));
          item.y = Math.max(5, Math.min(95, Math.round(y * 10) / 10));
          el.style.left = item.x + '%';
          el.style.top = item.y + '%';
          el.querySelector('.coord-badge').innerText = `${Math.round(item.x)},${Math.round(item.y)}`;
        }
        
        function onMouseUp() {
          window.removeEventListener('mousemove', onMouseMove);
          window.removeEventListener('mouseup', onMouseUp);
          currentState.agent_notes = `User moved [${item.label}] to coordinates X: ${item.x}%, Y: ${item.y}%`;
          updateState(currentState);
        }
        
        window.addEventListener('mousemove', onMouseMove);
        window.addEventListener('mouseup', onMouseUp);
      };

      canvas.appendChild(el);

      // Sidebar telemetry card
      telemetryHtml += `
        <div class="item-card">
          <div class="item-card-header">
            <span>${item.label} (${item.id})</span>
            <span style="color: #60a5fa;">X:${item.x} Y:${item.y}</span>
          </div>
          <div style="color: var(--muted);">${item.note || 'No specific note'}</div>
        </div>
      `;
    });

    document.getElementById('item-telemetry').innerHTML = telemetryHtml;
  }

  function changeMode(mode) {
    let defaultItems = [];
    if(mode === 'football') {
      defaultItems = [
        { id: '1', label: 'GK', x: 50, y: 85, note: 'Goalie' },
        { id: '2', label: 'RB', x: 80, y: 60, note: 'Right Back' },
        { id: '3', label: 'LB', x: 20, y: 60, note: 'Left Back' },
        { id: '6', label: 'CDM', x: 50, y: 50, note: 'Holding Mid' },
        { id: '9', label: 'ST', x: 50, y: 20, note: 'Striker' }
      ];
    } else if(mode === 'basketball') {
      defaultItems = [
        { id: '1', label: 'PG', x: 50, y: 70, note: 'Point Guard' },
        { id: '2', label: 'SG', x: 30, y: 50, note: 'Shooting Guard' },
        { id: '3', label: 'SF', x: 70, y: 50, note: 'Small Forward' },
        { id: '4', label: 'PF', x: 35, y: 30, note: 'Power Forward' },
        { id: '5', label: 'C', x: 65, y: 30, note: 'Center' }
      ];
    } else if(mode === 'chess') {
      defaultItems = [
        { id: 'k', label: '♔', x: 50, y: 85, note: 'White King' },
        { id: 'q', label: '♕', x: 40, y: 85, note: 'White Queen' },
        { id: 'r1', label: '♖', x: 10, y: 85, note: 'Rook Left' },
        { id: 'r2', label: '♖', x: 90, y: 85, note: 'Rook Right' }
      ];
    } else {
      defaultItems = [
        { id: 'a', label: 'NodeA', x: 30, y: 40, note: 'Primary node' },
        { id: 'b', label: 'NodeB', x: 70, y: 60, note: 'Secondary node' }
      ];
    }
    updateState({ mode: mode, agent_notes: `Switched board mode to ${mode}. Ready for spatial tracking.`, items: defaultItems });
  }

  function resetState() {
    changeMode('football');
  }

  setInterval(fetchState, 1500);
  fetchState();
</script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
def get_index():
    return HTML_PAGE

@app.get("/state")
def get_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as f:
            return json.load(f)
    return default_state

@app.post("/state")
async def post_state(request: Request):
    data = await request.json()
    with open(STATE_FILE, "w") as f:
        json.dump(data, f, indent=2)
    return {"status": "ok"}

if __name__ == "__main__":
    def run_server():
        uvicorn.run(app, host="127.0.0.1", port=5050, log_level="warning")
    
    t = threading.Thread(target=run_server, daemon=True)
    t.start()
    print("Agent Spatial Memory Bridge running at http://127.0.0.1:5050")
    webbrowser.open("http://127.0.0.1:5050")
    
    try:
        import time
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass
