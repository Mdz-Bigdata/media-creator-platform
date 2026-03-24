# Media Creator Platform

Integrated AI-powered video creation platform combining AutoClip and AIcut functionality.

## Features

- **Video Download**: YouTube/Bilibili video download with yt-dlp
- **AI Clipping**: Automatic video clipping using Tongyi Qianwen AI
- **Timeline Editor**: Professional timeline editing from AIcut
- **Export & Render**: High-quality video export
- **Collection Management**: Organize clips into collections

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.10+
- Node.js 18+

### Installation

1. Clone and setup:
```bash
./start.sh
```

2. Access the platform:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Project Structure

```
media-creator-platform/
├── backend/          # FastAPI backend (from AutoClip)
├── frontend/         # React frontend (from AutoClip)
├── python-services/  # AIcut SDK integration
├── data/            # Project data storage
└── ai_workspace/    # AIcut workspace
```

## Workflow

1. **Download** → Download videos from YouTube/Bilibili
2. **AI Clip** → Automatically generate clips with AI
3. **Edit** → Edit clips in timeline editor
4. **Export** → Render and export final videos

## Development

Start services individually:

```bash
# Backend (worktree-local virtual environment)
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements.txt
cd backend
uvicorn main:app --reload

# Frontend
cd frontend
npm install
npm run dev
```

## API Endpoints

- `POST /api/v1/download/youtube` - Download from YouTube
- `POST /api/v1/clips/analyze` - Analyze video for clipping
- `GET /api/v1/timeline/{project_id}` - Get timeline data
- `POST /api/v1/export/start` - Start export job

## License

MIT
