#!/bin/bash

uvicorn backend.main:app --host 0.0.0.0 --port 8000 &

streamlit run app.py --server.port $PORT --server.address 0.0.0.0