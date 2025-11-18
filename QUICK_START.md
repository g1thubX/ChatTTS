# ChatTTS API - Quick Start Guide

## 🚀 5-Minute Setup

### Prerequisites
- Docker installed
- Python 3.11+ (optional, for the Python runner script)

### Step 1: Start the API

**Choose one method:**

#### Method A: Using Python Script (Cross-platform)
```bash
python run_docker.py
```

#### Method B: Using Shell Script (Linux/macOS)
```bash
chmod +x run_docker.sh
./run_docker.sh
```

#### Method C: Using Batch Script (Windows)
```cmd
run_docker.bat
```

#### Method D: Using Docker Compose
```bash
docker-compose up -d
```

### Step 2: Wait for Startup
- First run takes 5-10 minutes (downloads models)
- Subsequent runs take 1-2 minutes
- Script will show when API is ready

### Step 3: Open Web Testing Interface
```
http://localhost:8000
```

### Step 4: Test the API
1. Click "Check Health" button
2. Enter text in the text area
3. Click "Generate Speech"
4. Play and download the audio

## 📝 Common Commands

### View Logs
```bash
docker logs -f chattts-api-container
```

### Stop Container
```bash
# Using script
python run_docker.py stop

# Or manually
docker stop chattts-api-container
```

### Restart Container
```bash
python run_docker.py restart
```

### Clean Up
```bash
python run_docker.py clean
```

## 🧪 Test the API

### Using Web Interface
Just open `http://localhost:8000` in your browser!

### Using Python Script
```bash
python app/test_api_manual.py
```

### Using cURL
```bash
# Health check
curl http://localhost:8000/health

# Generate speech
curl -X POST http://localhost:8000/tts \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello world"}' \
  --output audio.mp3
```

### Using Python Requests
```python
import requests

# Health check
response = requests.get('http://localhost:8000/health')
print(response.json())

# Generate speech
response = requests.post('http://localhost:8000/tts', json={
    'text': 'Hello, this is a test'
})
with open('output.mp3', 'wb') as f:
    f.write(response.content)
```

## 🔗 API Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/` | API information |
| GET | `/health` | Health check |
| POST | `/tts` | Generate speech from text |
| POST | `/tts-batch` | Generate speech from multiple texts |
| GET | `/docs` | Swagger UI documentation |
| GET | `/redoc` | ReDoc documentation |

## 📊 API Parameters

### Text-to-Speech (POST /tts)

```json
{
  "text": "Your text here",
  "language": "en",
  "skip_refine_text": false,
  "temperature": 0.3,
  "top_p": 0.7,
  "top_k": 20
}
```

- **text**: Required. Text to convert to speech
- **language**: "en" (English) or "zh" (Chinese). Default: "en"
- **skip_refine_text**: Skip text refinement. Default: false
- **temperature**: 0-1. Higher = more creative. Default: 0.3
- **top_p**: 0-1. Nucleus sampling. Default: 0.7
- **top_k**: Integer. Top K tokens. Default: 20

## 🐛 Troubleshooting

### Container won't start
```bash
# Check if port 8000 is already in use
lsof -i :8000  # macOS/Linux
netstat -ano | findstr :8000  # Windows

# Use different port
docker run -p 8001:8000 chattts-api:latest
```

### API not responding
```bash
# Check container status
docker ps | grep chattts-api

# View logs
docker logs chattts-api-container

# Check if API is ready
curl http://localhost:8000/health
```

### Model download fails
- Check internet connection
- Check disk space (need ~20GB)
- Check Docker memory limit
- Models download in first request, may take time

### Out of memory
```bash
# Run with less memory usage or
# Stop other applications
# Or run on machine with more RAM
```

## 📚 Documentation

For detailed information, see:

- **Docker Guide**: [DOCKER_README.md](DOCKER_README.md)
- **Implementation Details**: [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)
- **API Documentation**: [app/README.md](app/README.md)
- **API Swagger UI**: http://localhost:8000/docs (when running)

## 🎯 Next Steps

1. ✅ API is running - test with web interface
2. 📖 Read DOCKER_README.md for detailed setup
3. 🔧 Integrate API into your application
4. 📝 Review API endpoint documentation
5. 🚀 Deploy to production

## 💡 Tips

- First run downloads large models (~2GB) - be patient!
- Web interface has real-time health monitoring
- Python test script provides comprehensive API testing
- Docker volumes cache models for faster restarts
- API documentation is interactive at `/docs`

## 🆘 Need Help?

1. Check troubleshooting section above
2. Review Docker logs: `docker logs -f chattts-api-container`
3. Visit API docs: http://localhost:8000/docs
4. Check main ChatTTS repo: https://github.com/2noise/ChatTTS

---

**That's it! Your ChatTTS API is ready to use!** 🎉
