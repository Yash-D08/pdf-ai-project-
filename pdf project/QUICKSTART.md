# Quick Start Guide

## 🚀 Get Started in 3 Steps

### Step 1: Setup Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your API keys (optional for demo)
# OPENAI_API_KEY=sk-...
# ELEVENLABS_API_KEY=... (optional)
```

**Note**: The app works without API keys using mock providers for demo purposes.

### Step 2: Start Services

```bash
# Build and start all services
docker-compose up --build

# Wait for all services to be healthy (about 30 seconds)
# You should see:
# - Backend: http://localhost:8000
# - Frontend: http://localhost:3000
# - Redis: running
# - Worker: processing jobs
```

### Step 3: Test the Application

1. **Open Frontend**: http://localhost:3000
2. **Upload a PDF**: Drag and drop a PDF file (5-20 pages recommended)
3. **Select Language**: Choose English, Hindi, or Marathi
4. **Wait for Processing**: Job will process in background (2-5 minutes for typical PDF)
5. **View Results**: Browse Summary, MCQs, Flashcards, Questions, and Audio tabs

## 📝 Sample curl Commands

### Upload PDF

```bash
curl -X POST "http://localhost:8000/upload" \
  -F "file=@your_file.pdf" \
  -F "language=en"
```

Response:
```json
{
  "job_id": "abc123-def456-...",
  "status": "queued",
  "message": "PDF uploaded successfully. Processing started."
}
```

### Check Job Status

```bash
curl "http://localhost:8000/job/abc123-def456-..."
```

### Download Audio

```bash
curl -O "http://localhost:8000/download/audio/abc123-def456-..."
```

### Download JSON Results

```bash
curl -O "http://localhost:8000/download/json/abc123-def456-..."
```

## 🧪 Run Tests

```bash
# Backend tests
cd backend
pip install -r requirements.txt pytest
pytest tests/ -v

# Frontend build test
cd frontend
npm install
npm run build
```

## 🔍 Verify Installation

1. **Check Services**:
   ```bash
   docker-compose ps
   # All services should be "Up"
   ```

2. **Check Backend Health**:
   ```bash
   curl http://localhost:8000/
   # Should return: {"status":"ok",...}
   ```

3. **Check Redis**:
   ```bash
   docker-compose exec redis redis-cli ping
   # Should return: PONG
   ```

4. **Check Worker**:
   ```bash
   docker-compose logs worker | tail -20
   # Should show worker ready messages
   ```

## ⚠️ Troubleshooting

### Port Already in Use

```bash
# Change ports in docker-compose.yml or stop conflicting services
docker-compose down
# Edit docker-compose.yml ports
docker-compose up --build
```

### Worker Not Processing

```bash
# Check worker logs
docker-compose logs worker

# Restart worker
docker-compose restart worker
```

### Frontend Can't Connect

- Check `VITE_API_URL` in frontend/.env
- Verify backend is running: `curl http://localhost:8000/`
- Check browser console for errors

## 📊 Expected Processing Times

- Small PDF (5-10 pages): 1-3 minutes
- Medium PDF (10-20 pages): 3-5 minutes
- Large PDF (20+ pages): 5-10 minutes

Times vary based on:
- LLM API response time
- Number of chunks
- Network speed

## ✅ Acceptance Checklist

Before considering the MVP complete, verify:

- [ ] `docker-compose up --build` runs without errors
- [ ] Frontend loads at http://localhost:3000
- [ ] Can upload a PDF file
- [ ] Job status updates correctly
- [ ] Results appear with summary, MCQs, flashcards, questions
- [ ] Audio download works
- [ ] Can copy/export content
- [ ] All tabs display correctly

## 🎯 Next Steps

1. Add your OpenAI API key for real LLM generation
2. Test with various PDF types
3. Customize prompts in `backend/app/services/prompts.py`
4. Adjust chunk size in `backend/app/services/chunker.py`
5. Deploy to production (see README.md)

---

**Need Help?** Check the main README.md for detailed documentation.

