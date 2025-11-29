# PDF Study Automation MVP

A production-ready MVP that converts PDF documents into comprehensive study materials including summaries, multiple-choice questions, flashcards, and short-answer questions using LLM technology.

## 🚀 Features

- **PDF Text Extraction**: Extracts and cleans text from PDF files
- **Intelligent Chunking**: Splits large documents into manageable chunks
- **Study Material Generation**:
  - Concise summaries with key points
  - 8-12 Multiple Choice Questions (MCQs) with explanations
  - 10 Flashcards (front/back pairs)
  - 8 Short-answer questions with model answers
- **Text-to-Speech**: Generates audio summaries (MP3)
- **Multi-language Support**: English, Hindi, Marathi
- **Background Processing**: Async job processing with Redis Queue
- **Modern UI**: React frontend with Tailwind CSS
- **Docker Support**: Full containerization with docker-compose

## 📋 Prerequisites

- Docker and Docker Compose
- (Optional) OpenAI API key for LLM generation
- (Optional) ElevenLabs API key for premium TTS

## 🛠️ Quick Start

### 1. Clone and Setup

```bash
# Clone the repository
git clone <repository-url>
cd pdf-project

# Copy environment variables
cp .env.example .env

# Edit .env and add your API keys (optional for demo)
# OPENAI_API_KEY=your_key_here
# ELEVENLABS_API_KEY=your_key_here (optional)
```

### 2. Run with Docker Compose

```bash
# Build and start all services
docker-compose up --build

# Or run in background
docker-compose up -d --build
```

This will start:
- **Backend API**: http://localhost:8000
- **Frontend**: http://localhost:3000
- **Redis**: localhost:6379
- **RQ Worker**: Background job processor

### 3. Access the Application

Open your browser and navigate to:
- **Frontend**: http://localhost:3000
- **API Docs**: http://localhost:8000/docs

## 📁 Project Structure

```
pdf-project/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── models.py            # Pydantic models
│   │   ├── workers.py           # RQ worker functions
│   │   └── services/
│   │       ├── pdf_extract.py   # PDF text extraction
│   │       ├── chunker.py       # Text chunking
│   │       ├── llm_client.py     # LLM provider wrapper
│   │       ├── generator.py     # Study material generator
│   │       ├── prompts.py       # LLM prompts
│   │       └── tts.py           # Text-to-speech
│   ├── tests/                   # Test files
│   ├── scripts/                 # Utility scripts
│   ├── Dockerfile              # Backend container
│   └── requirements.txt        # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── App.jsx             # Main app component
│   │   ├── api.js              # API client
│   │   ├── pages/              # Page components
│   │   └── components/         # UI components
│   ├── Dockerfile              # Frontend container
│   └── package.json            # Node dependencies
├── docker-compose.yml          # Docker orchestration
├── .env.example                # Environment variables template
└── README.md                   # This file
```

## 🔧 Configuration

### Environment Variables

Edit `.env` file or set environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key for LLM | (optional, uses mock if not set) |
| `ELEVENLABS_API_KEY` | ElevenLabs API key for TTS | (optional, uses gTTS if not set) |
| `LLM_PROVIDER` | LLM provider: `openai`, `mock`, `auto` | `auto` |
| `REDIS_URL` | Redis connection URL | `redis://localhost:6379/0` |
| `STORAGE_PATH` | Path for file storage | `./storage` |
| `MAX_FILE_SIZE` | Maximum upload size (bytes) | `52428800` (50MB) |

### Without API Keys (Demo Mode)

The application works without API keys using mock providers:
- Mock LLM generates sample structured responses
- gTTS (Google Text-to-Speech) for audio (free, no API key needed)

## 📡 API Endpoints

### Upload PDF

```bash
curl -X POST "http://localhost:8000/upload" \
  -F "file=@sample.pdf" \
  -F "language=en"
```

**Response:**
```json
{
  "job_id": "uuid-here",
  "status": "queued",
  "message": "PDF uploaded successfully. Processing started."
}
```

### Get Job Status

```bash
curl "http://localhost:8000/job/{job_id}"
```

**Response:**
```json
{
  "job_id": "uuid-here",
  "status": "done",
  "progress": 100,
  "summary": "Generated summary...",
  "key_points": ["Point 1", "Point 2"],
  "mcqs": [...],
  "flashcards": [...],
  "short_answer_questions": [...]
}
```

### Download Audio

```bash
curl -O "http://localhost:8000/download/audio/{job_id}"
```

### Download JSON Results

```bash
curl -O "http://localhost:8000/download/json/{job_id}"
```

## 🧪 Testing

### Backend Tests

```bash
cd backend
pip install -r requirements.txt pytest pytest-cov
pytest tests/ -v
```

### Run Specific Tests

```bash
# Test PDF extraction
pytest tests/test_pdf_extract.py -v

# Test chunking
pytest tests/test_chunker.py -v

# Test LLM client
pytest tests/test_llm_client.py -v

# Test prompts
pytest tests/test_prompts.py -v
```

## 🧹 Cleanup

### Manual Cleanup

Remove old files (older than 24 hours):

```bash
cd backend
python scripts/cleanup.py
```

### Automated Cleanup (Cron)

Add to crontab for daily cleanup:

```bash
0 2 * * * cd /path/to/project/backend && python scripts/cleanup.py
```

## 🚢 Deployment

### Deploy to Production

1. **Set Environment Variables**:
   ```bash
   export OPENAI_API_KEY=your_key
   export REDIS_URL=redis://your-redis:6379/0
   export STORAGE_PATH=/app/storage
   ```

2. **Build and Push Docker Images**:
   ```bash
   docker build -t your-registry/pdf-study-backend ./backend
   docker build -t your-registry/pdf-study-frontend ./frontend
   docker push your-registry/pdf-study-backend
   docker push your-registry/pdf-study-frontend
   ```

3. **Deploy with Docker Compose**:
   ```bash
   docker-compose -f docker-compose.prod.yml up -d
   ```

### Deploy to Render/Vercel

**Backend (Render)**:
- Create a new Web Service
- Use Dockerfile from `backend/`
- Set environment variables
- Add Redis addon

**Frontend (Vercel)**:
- Connect GitHub repository
- Build command: `cd frontend && npm run build`
- Output directory: `frontend/dist`
- Set `VITE_API_URL` environment variable

## 📝 Usage Workflow

1. **Upload PDF**: Drag and drop or select a PDF file (max 50MB)
2. **Select Language**: Choose English, Hindi, or Marathi
3. **Wait for Processing**: Job status updates automatically
4. **View Results**: Browse summaries, MCQs, flashcards, and questions
5. **Download**: Export to TXT, download audio, or JSON

## 🔍 Troubleshooting

### Backend not starting

- Check Redis is running: `docker-compose ps`
- Verify environment variables in `.env`
- Check logs: `docker-compose logs backend`

### Worker not processing jobs

- Check worker logs: `docker-compose logs worker`
- Verify Redis connection: `docker-compose exec redis redis-cli ping`
- Check job queue: `docker-compose exec backend python -c "from app.workers import job_queue; print(job_queue.count)"`

### Frontend can't connect to backend

- Verify `VITE_API_URL` in frontend environment
- Check CORS settings in `backend/app/main.py`
- Ensure backend is accessible: `curl http://localhost:8000/`

### LLM errors

- Verify API key is set correctly
- Check API quota/limits
- Review logs for specific error messages
- Mock provider will be used if API key is missing

## 📊 Job Status Flow

```
queued → extracting → chunking → generating → done
                                    ↓
                                 error
```

## 🎯 Acceptance Criteria Checklist

- [x] Run `docker-compose up --build` successfully
- [x] Frontend accessible on localhost:3000
- [x] Upload PDF (5-20 pages) and receive results
- [x] Summary, MCQs, flashcards, and questions generated
- [x] Audio download link works
- [x] All endpoints functional
- [x] Tests pass
- [x] README with instructions

## 📄 License

MIT License - See LICENSE file for details

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📧 Support

For issues and questions, please open an issue on GitHub.

---

**Built with**: FastAPI, React, Redis, Docker, OpenAI, and ❤️

