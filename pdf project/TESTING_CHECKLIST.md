# Testing Checklist

Use this checklist to verify the MVP works correctly.

## ✅ Pre-Flight Checks

- [ ] Docker and Docker Compose installed
- [ ] `.env` file created (can be empty for demo mode)
- [ ] Ports 3000, 8000, 6379 available
- [ ] At least 2GB free disk space

## 🚀 Initial Setup

- [ ] Run `docker-compose up --build` successfully
- [ ] All services start without errors
- [ ] No port conflicts
- [ ] All containers show "Up" status in `docker-compose ps`

## 🌐 Frontend Tests

- [ ] Frontend loads at http://localhost:3000
- [ ] Page displays "PDF Study Automation" header
- [ ] Upload form is visible
- [ ] Language dropdown works (English, Hindi, Marathi)
- [ ] Drag-and-drop area is visible
- [ ] File browser button works

## 📤 Upload Tests

- [ ] Can select PDF file via file browser
- [ ] Can drag and drop PDF file
- [ ] File name displays after selection
- [ ] File size shows correctly
- [ ] Upload button is enabled with valid file
- [ ] Error message shows for non-PDF files
- [ ] Error message shows for files > 50MB
- [ ] Upload starts when clicking "Upload & Process"
- [ ] Redirects to status page after upload

## 📊 Status Page Tests

- [ ] Status page loads with job ID
- [ ] Job status displays (queued/extracting/chunking/generating/done)
- [ ] Progress bar appears and updates
- [ ] Progress percentage updates (0% → 100%)
- [ ] Status text changes appropriately:
  - [ ] "Queued for processing..."
  - [ ] "Extracting text from PDF..."
  - [ ] "Splitting into chunks..."
  - [ ] "Generating study materials..."
- [ ] Page polls every 2-3 seconds
- [ ] Results appear when status is "done"

## 📝 Results Display Tests

### Summary Tab
- [ ] Summary tab displays
- [ ] Key points list shows (5-8 items)
- [ ] Summary text displays (200-300 words)
- [ ] Copy button works
- [ ] Export to TXT button works
- [ ] Copied notification appears

### MCQs Tab
- [ ] MCQs tab displays
- [ ] 8-12 MCQs shown
- [ ] Each MCQ has:
  - [ ] Question text
  - [ ] 4 options (A, B, C, D)
  - [ ] Correct answer marked with ✓
  - [ ] Explanation shown
- [ ] Copy All button works
- [ ] Export to TXT button works

### Flashcards Tab
- [ ] Flashcards tab displays
- [ ] 10 flashcards shown
- [ ] Each flashcard has:
  - [ ] Front side (question/term)
  - [ ] Back side (answer/definition)
- [ ] Cards display in grid layout
- [ ] Copy All button works
- [ ] Export to TXT button works

### Questions Tab
- [ ] Questions tab displays
- [ ] 8 short-answer questions shown
- [ ] Each question has:
  - [ ] Question text
  - [ ] Model answer
- [ ] Copy All button works
- [ ] Export to TXT button works

### Audio Tab
- [ ] Audio tab displays
- [ ] Audio player appears
- [ ] Audio plays when clicked
- [ ] Download Audio button works
- [ ] Download JSON button works
- [ ] Audio file downloads as MP3

## 🔌 API Endpoint Tests

### Health Check
```bash
curl http://localhost:8000/
```
- [ ] Returns `{"status":"ok",...}`

### Upload Endpoint
```bash
curl -X POST "http://localhost:8000/upload" \
  -F "file=@test.pdf" \
  -F "language=en"
```
- [ ] Returns job_id and status
- [ ] Job ID is valid UUID format
- [ ] Status is "queued"

### Job Status Endpoint
```bash
curl http://localhost:8000/job/{job_id}
```
- [ ] Returns job data
- [ ] Status updates correctly
- [ ] Progress updates (0-100)
- [ ] Results appear when done

### Download Audio
```bash
curl -O "http://localhost:8000/download/audio/{job_id}"
```
- [ ] Downloads MP3 file
- [ ] File is playable
- [ ] File size > 0

### Download JSON
```bash
curl -O "http://localhost:8000/download/json/{job_id}"
```
- [ ] Downloads JSON file
- [ ] JSON is valid
- [ ] Contains all result fields

## 🧪 Backend Tests

```bash
cd backend
pytest tests/ -v
```

- [ ] All tests pass
- [ ] test_pdf_extract.py passes
- [ ] test_chunker.py passes
- [ ] test_llm_client.py passes
- [ ] test_prompts.py passes

## 🔄 Error Handling Tests

- [ ] Invalid file type shows error
- [ ] File too large shows error
- [ ] Missing job ID shows 404
- [ ] Network error handled gracefully
- [ ] Worker error shows in status

## 📱 Responsive Design Tests

- [ ] UI works on desktop (1920x1080)
- [ ] UI works on tablet (768x1024)
- [ ] UI works on mobile (375x667)
- [ ] Tabs are accessible on mobile
- [ ] Buttons are tappable on mobile
- [ ] Text is readable on all sizes

## ⚡ Performance Tests

- [ ] Small PDF (5 pages) processes in < 3 minutes
- [ ] Medium PDF (10-15 pages) processes in < 5 minutes
- [ ] Large PDF (20+ pages) processes in < 10 minutes
- [ ] Frontend loads in < 2 seconds
- [ ] API responds in < 500ms

## 🔒 Security Tests

- [ ] Only PDF files accepted
- [ ] File size limit enforced (50MB)
- [ ] CORS headers present
- [ ] No sensitive data in logs
- [ ] Job IDs are UUIDs (not predictable)

## 🧹 Cleanup Tests

```bash
cd backend
python scripts/cleanup.py
```

- [ ] Old files deleted (> 24 hours)
- [ ] Recent files preserved
- [ ] Script runs without errors

## 📋 Final Acceptance

- [ ] All critical tests pass
- [ ] Can complete full workflow:
  1. Upload PDF
  2. Wait for processing
  3. View all results
  4. Download audio
  5. Export content
- [ ] No console errors
- [ ] No server errors in logs
- [ ] Documentation is clear

## 🎯 Demo Scenario

Test with a real PDF (5-20 pages):

1. [ ] Upload academic paper or textbook chapter
2. [ ] Wait for processing (2-5 minutes)
3. [ ] Verify summary makes sense
4. [ ] Check MCQs are relevant
5. [ ] Verify flashcards are useful
6. [ ] Confirm questions are appropriate
7. [ ] Listen to audio summary
8. [ ] Export all content

---

**Status**: ⬜ Not Started | 🟡 In Progress | ✅ Complete | ❌ Failed

**Notes**: 
- Test date: ___________
- Tester: ___________
- Issues found: ___________

