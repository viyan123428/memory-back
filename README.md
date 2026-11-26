# 🧠 Agent Spatial Memory & Visual Bridge

A lightweight local web app and Python bridge designed to cure LLM agents of spatial amnesia. It provides an interactive, standalone visual canvas (football pitch, basketball court, chessboard, or custom diagram) where users can drag items, while agents read and write exact numerical telemetry in real time.

---

# Why?
LLM agents notoriously struggle with 2D coordinate recall, relative positioning, and remembering layout states across conversation turns. This tool bridges the gap by acting as an external spatial memory via a shared JSON state file and a local web UI.

---

# Features
- **Standalone App**: Runs on FastAPI + Uvicorn locally and automatically opens a dedicated browser window.
- **Live Coordinate Telemetry**: Items track exact percentage-based coordinates (`X`, `Y` from 0-100) for resolution-independent agent reasoning.
- **Agent Notes Panel**: A live sidebar log where agents and users exchange tactical context.
- **Blank-Slate Reset**: Automatically resets to a clean default state on every startup to prevent cross-session clutter.

---

# Installation & Quickstart

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the application:
   ```bash
   python3 agent_visual_bridge.py
   ```

3. Open `http://127.0.0.1:5050` (or let it auto-launch in your browser).
