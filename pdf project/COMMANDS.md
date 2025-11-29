# Exact Commands to Run

## 🚀 Initial Setup

```bash
# 1. Navigate to project directory
cd "C:\Users\naray\OneDrive\Desktop\pdf project"

# 2. Copy environment file
cp .env.example .env

# 3. (Optional) Edit .env and add API keys
# OPENAI_API_KEY=your_key_here
# ELEVENLABS_API_KEY=your_key_here
```

## 🐳 Start the Application

```bash
# Build and start all services
docker-compose up --build

# Or run in detached mode
docker-compose up -d --build

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Stop and remove volumes
docker-compose down -v
```

## 📡 API Testing Commands

### 1. Health Check
```bash
curl http://localhost:8000/
```

### 2. Upload PDF
```bash
curl -X POST "http://localhost:8000/upload" \
  -F "file=@path/to/your/file.pdf" \
  -F "language=en"
```

**Save the job_id from response!**

### 3. Check Job Status
```bash
# Replace {job_id} with actual ID from upload response
curl http://localhost:8000/job/{job_id}
```

### 4. Download Audio
```bash
curl -O "http://localhost:8000/download/audio/{job_id}"
```

### 5. Download JSON Results
```bash
curl -O "http://localhost:8000/download/json/{job_id}"
```

## 🧪 Testing Commands

### Backend Tests
```bash
cd backend
pip install -r requirements.txt pytest
pytest tests/ -v

# Run specific test file
pytest tests/test_chunker.py -v

# Run with coverage
pytest tests/ --cov=app --cov-report=term-missing
```

### Frontend Build Test
```bash
cd frontend
npm install
npm run build
npm run preview
```

## 🔍 Debugging Commands

### Check Service Status
```bash
docker-compose ps
```

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f worker
docker-compose logs -f frontend
```

### Check Redis
```bash
docker-compose exec redis redis-cli ping
docker-compose exec redis redis-cli keys "*"
```

### Check Worker Queue
```bash
docker-compose exec backend python -c "from app.workers import job_queue; print(f'Jobs in queue: {job_queue.count}')"
```

### Access Backend Shell
```bash
docker-compose exec backend bash
```

### Access Frontend Container
```bash
docker-compose exec frontend sh
```

## 🧹 Cleanup Commands

### Remove Old Files
```bash
cd backend
python scripts/cleanup.py
```

### Clean Docker
```bash
# Remove stopped containers
docker-compose down

# Remove images
docker-compose down --rmi all

# Remove volumes (WARNING: deletes all data)
docker-compose down -v
```

## 🔄 Restart Services

```bash
# Restart all
docker-compose restart

# Restart specific service
docker-compose restart backend
docker-compose restart worker
```

## 📊 Monitor Jobs

### Check Job Status in Redis
```bash
docker-compose exec redis redis-cli
> KEYS job_status:*
> GET job_status:{job_id}
```

### View Worker Activity
```bash
docker-compose logs -f worker | grep "Job"
```

## 🚢 Production Commands

### Build for Production
```bash
# Backend
cd backend
docker build -t pdf-study-backend:latest .

# Frontend
cd frontend
docker build -t pdf-study-frontend:latest .
```

### Push to Registry
```bash
docker tag pdf-study-backend:latest your-registry/pdf-study-backend:latest
docker push your-registry/pdf-study-backend:latest
```

## 🐛 Common Issues & Fixes

### Port Already in Use
```bash
# Find process using port
netstat -ano | findstr :8000
netstat -ano | findstr :3000

# Kill process (Windows)
taskkill /PID <pid> /F
```

### Redis Connection Error
```bash
# Restart Redis
docker-compose restart redis

# Check Redis health
docker-compose exec redis redis-cli ping
```

### Worker Not Processing
```bash
# Check worker logs
docker-compose logs worker

# Restart worker
docker-compose restart worker

# Check queue
docker-compose exec backend python -c "from app.workers import job_queue; print(job_queue.count)"
```

---

**Note**: Replace `{job_id}` with actual job IDs from API responses.

