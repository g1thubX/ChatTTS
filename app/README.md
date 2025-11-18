# ChatTTS API Application

This directory contains the FastAPI-based ChatTTS API implementation and testing tools.

## Structure

```
app/
├── main.py              # FastAPI application entry point
├── start.sh             # Shell script to start the app
├── test_api_manual.py   # Manual test script for API endpoints
├── test_api.vue         # Vue component for testing (standalone)
├── index.html           # HTML file with embedded Vue test interface
├── requirements.txt     # Python dependencies for the API
└── README.md            # This file
```

## Features

### FastAPI Application (`main.py`)

The API provides the following features:

1. **Text-to-Speech Endpoint** (`POST /tts`)
   - Convert single text to speech
   - Configurable parameters (temperature, top_p, top_k)
   - Returns MP3 audio file

2. **Batch Text-to-Speech Endpoint** (`POST /tts-batch`)
   - Convert multiple texts in one request
   - Returns JSON status information

3. **Health Check Endpoint** (`GET /health`)
   - Monitor API and model status
   - Returns service health information

4. **API Documentation**
   - Swagger UI: `GET /docs`
   - ReDoc: `GET /redoc`

### CORS Support
All endpoints support Cross-Origin requests, allowing integration with web frontends.

## Running the API

### Option 1: Using Docker (Recommended)

```bash
# From project root directory
python run_docker.py run
```

### Option 2: Local Development

```bash
# Install dependencies
pip install -r app/requirements.txt

# Install main requirements
pip install -r requirements.txt

# Run the API
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Option 3: Using the start script

```bash
bash app/start.sh
```

## Testing

### Web Testing Interface

Open your browser and navigate to:
```
http://localhost:8000
```

This will load the interactive Vue-based testing interface where you can:
- Check API health
- Convert text to speech
- Perform batch operations
- View API logs and responses

### Manual Testing Script

Run the comprehensive test suite:

```bash
# Run all tests
python app/test_api_manual.py

# Run specific tests
python app/test_api_manual.py --health     # Health check only
python app/test_api_manual.py --tts        # TTS endpoint only
python app/test_api_manual.py --batch      # Batch TTS only
python app/test_api_manual.py --invalid    # Error handling test

# Test against remote API
python app/test_api_manual.py --url http://api.example.com:8000
```

### cURL Testing

```bash
# Health check
curl http://localhost:8000/health

# Text-to-speech
curl -X POST http://localhost:8000/tts \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello world"}' \
  --output output.mp3

# Batch processing
curl -X POST http://localhost:8000/tts-batch \
  -H "Content-Type: application/json" \
  -d '["Text 1", "Text 2", "Text 3"]'
```

### Python Testing

```python
import requests

# Health check
response = requests.get('http://localhost:8000/health')
print(response.json())

# Text-to-speech
response = requests.post('http://localhost:8000/tts', json={
    'text': 'Hello, this is a test',
    'temperature': 0.3
})

with open('output.mp3', 'wb') as f:
    f.write(response.content)
```

## API Endpoints Reference

### 1. GET `/`
Root endpoint - returns API information

**Response:**
```json
{
  "name": "ChatTTS API",
  "version": "1.0.0",
  "description": "Text-to-Speech API powered by ChatTTS",
  "endpoints": {...}
}
```

### 2. GET `/health`
Health check endpoint

**Response:**
```json
{
  "status": "ok",
  "message": "ChatTTS API is running",
  "model_loaded": true
}
```

### 3. POST `/tts`
Convert text to speech

**Request Body:**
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

**Response:** MP3 audio file (audio/mpeg)

**Parameters:**
- `text` (string, required): Text to convert
- `language` (string, optional): "en" or "zh", default: "en"
- `skip_refine_text` (boolean, optional): Skip text refinement, default: false
- `temperature` (number, optional): 0-1, default: 0.3
- `top_p` (number, optional): 0-1, default: 0.7
- `top_k` (number, optional): integer, default: 20

### 4. POST `/tts-batch`
Convert multiple texts to speech

**Request Body:**
```json
["Text 1", "Text 2", "Text 3"]
```

**Response:**
```json
{
  "status": "success",
  "message": "Successfully generated 3 audio samples",
  "count": 3
}
```

### 5. GET `/docs`
Swagger UI API documentation

### 6. GET `/redoc`
ReDoc API documentation

## Configuration

### Model Loading

The API tries to load models in this order:
1. Local source (default)
2. HuggingFace Hub (if local fails)

Models are cached in:
- PyTorch cache: `~/.cache/torch`
- HuggingFace cache: `~/.cache/huggingface`

### Environment Variables

```bash
# Python settings
PYTHONUNBUFFERED=1          # Unbuffered output
PYTORCH_ENABLE_MPS_FALLBACK=1  # macOS GPU support
```

### Parameters Explanation

- **temperature**: Controls randomness (0-1)
  - Lower values (0.1-0.3): More consistent, predictable output
  - Higher values (0.7-1.0): More varied, creative output

- **top_p**: Nucleus sampling parameter (0-1)
  - 0.7 means keep cumulative probability of top tokens until 70%
  - Lower values: More focused
  - Higher values: More diverse

- **top_k**: Keep only top K most likely tokens
  - Smaller values (10-20): More conservative
  - Larger values (50+): More diverse

## Performance Tips

1. **For faster generation:**
   - Increase temperature (0.5-0.7)
   - Use smaller texts
   - Run on GPU if available

2. **For better quality:**
   - Lower temperature (0.1-0.3)
   - Enable text refinement
   - Use longer, more descriptive texts

3. **For batch processing:**
   - Process multiple texts together for efficiency
   - Batch operation doesn't necessarily use more memory
   - Returns status, not audio files

## Dependencies

See `requirements.txt` for the complete list of dependencies.

Key dependencies:
- `fastapi`: Web framework
- `uvicorn`: ASGI server
- `torch` & `torchaudio`: PyTorch and audio processing
- `transformers`: Model handling
- `pydantic`: Data validation

## Troubleshooting

### API won't start

```bash
# Check if port 8000 is in use
lsof -i :8000

# Use a different port
python -m uvicorn app.main:app --host 0.0.0.0 --port 8001
```

### Model loading fails

```bash
# Check logs for detailed error messages
# First run may take 5-10 minutes to download models

# Try using HuggingFace Hub directly
# Edit main.py line: chat.load(source="huggingface")
```

### Out of memory errors

```bash
# Limit text length
# Process fewer texts in batch
# Run on machine with more RAM or GPU
```

### Slow generation

- Check CPU/GPU usage
- Generate shorter texts
- Batch process multiple texts

## Development

### Running with auto-reload

```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Debugging

```bash
# Set debug logging
export PYTHONUNBUFFERED=1

# Run with verbose output
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --log-level debug
```

### Adding new endpoints

Edit `app/main.py` and add new route handlers:

```python
@app.post("/your-new-endpoint")
async def your_endpoint(request_data: YourModel):
    # Implementation
    pass
```

## License

See the main repository for license information.

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review API logs: Check FastAPI startup messages
3. Consult the main ChatTTS repository: https://github.com/2noise/ChatTTS
4. Open an issue on GitHub
