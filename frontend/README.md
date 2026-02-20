# Frontend

This project includes two UI implementations:

- `flask/`: primary frontend used for deployment.
- `streamlit/`: optional exploratory UI.

## Run Flask frontend

```powershell
.\.venv\Scripts\python.exe frontend\flask\app.py
```

The Flask frontend expects the backend API at:

- `http://127.0.0.1:8000` by default
- or `API_BASE_URL` if set
