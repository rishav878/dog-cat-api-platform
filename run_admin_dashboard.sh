#!/bin/bash
echo "Starting Admin Dashboard on http://localhost:8502 ..."
cd "$(dirname "$0")"
streamlit run frontend/admin_dashboard.py --server.port 8502
