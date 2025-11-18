#!/bin/bash

# Start the FastAPI application
cd /app
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --log-level info
