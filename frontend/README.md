# Paper frontend

Static HTML, CSS, JavaScript, and Tailwind CSS frontend. No Node.js or build step is required. It uses the existing backend endpoints for PDF upload, document questions, and voice questions.

## Run locally

1. Start the FastAPI backend on `http://127.0.0.1:8000`.
2. In a second terminal, run:

   ```sh
   cd frontend
   python3 server.py
   ```

3. Open `http://127.0.0.1:5500`.

The small Python development server serves the static files and forwards `/api/...` requests to FastAPI on the same origin. Set `BACKEND_URL` before starting it if the backend uses another address, for example `BACKEND_URL=http://localhost:9000 python3 server.py`.

The sidebar reads saved document metadata from the project's local SQLite database in read-only mode, so previously uploaded PDFs appear when the frontend starts. New uploads continue to use the backend upload endpoint. Tailwind CSS loads from its CDN.
