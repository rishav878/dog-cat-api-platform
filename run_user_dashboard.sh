#!/bin/bash
echo "Starting User Dashboard on http://localhost:8501 ..."
cd "$(dirname "$0")"
streamlit run frontend/user_dashboard.py --server.port 8501
