# ChatTTS API - Docker Setup and Usage Guide

This guide explains how to build and run the ChatTTS API in Docker containers.

## Contents

1. [Prerequisites](#prerequisites)
2. [Quick Start](#quick-start)
3. [Running with Docker](#running-with-docker)
4. [Running with Docker Compose](#running-with-docker-compose)
5. [API Testing](#api-testing)
6. [API Endpoints](#api-endpoints)
7. [Troubleshooting](#troubleshooting)

## Prerequisites

Before you begin, make sure you have the following installed:

- **Docker**: [Install Docker](https://docs.docker.com/get-docker/)
- **Docker Compose** (optional): [Install Docker Compose](https://docs.docker.com/compose/install/)
- **Python 3.11+** (for using the Python runner script)

### System Requirements

- **Disk Space**: At least 20GB for model downloads and Docker layers
- **Memory**: At least 8GB RAM recommended (16GB+ for better performance)
- **VRAM**: If using GPU, at least 4GB VRAM recommended
- **Network**: Good internet connection for model downloading (first run)

## Quick Start

### Option 1: Using Python Script (Recommended - Cross-platform)

This method works on **Windows, macOS, and Linux**:

```bash
# Make the script executable (Linux/macOS only)
chmod +x run_docker.py

# Build and run the container
python run_docker.py

# Or using the long form
python run_docker.py run
```

### Option 2: Using Shell Script (Linux/macOS)

```bash
# Make the script executable
chmod +x run_docker.sh

# Build and run the container
./run_docker.sh run
```

### Option 3: Using Batch Script (Windows)

```cmd
# Run the batch script
run_docker.bat run
```

### Option 4: Manual Docker Commands

```bash
# Build the image
docker build -t chattts-api:latest .

# Run the container
docker run -d \
  --name chattts-api-container \
  -p 8000:8000 \
  -v pytorch_cache:/root/.cache/torch \
  -v huggingface_cache:/root/.cache/huggingface \
  chattts-api:latest
```

## Running with Docker

### Build the Docker Image

```bash
python run_docker.py build
# or
docker build -t chattts-api:latest .
```

### Run the Container

```bash
python run_docker.py run
# or
docker run -d \
  --name chattts-api-container \
  -p 8000:8000 \
  -v pytorch_cache:/root/.cache/torch \
  -v huggingface_cache:/root/.cache/huggingface \
  chattts-api:latest
```

### Access the API

Once the container is running, the API will be available at:

- **API URL**: `http://localhost:8000`
- **API Documentation**: `http://localhost:8000/docs` (Swagger UI)
- **ReDoc**: `http://localhost:8000/redoc`

### Common Docker Commands

```bash
# View logs
docker logs -f chattts-api-container

# Stop the container
docker stop chattts-api-container

# Restart the container
docker restart chattts-api-container

# Remove the container
docker rm chattts-api-container

# Remove the image
docker rmi chattts-api:latest

# List running containers
docker ps

# List all containers
docker ps -a

# View container details
docker inspect chattts-api-container
```

## Running with Docker Compose

Docker Compose makes it easier to manage the container with predefined settings:

```bash
# Start the service
docker-compose up -d

# Stop the service
docker-compose down

# View logs
docker-compose logs -f

# Rebuild the image
docker-compose build --no-cache

# Restart service
docker-compose restart
```

The `docker-compose.yml` file includes:
- Automatic port mapping (8000:8000)
- Volume mounts for caching models
- Health checks
- Automatic restart policy

## API Testing

### Using the Web Interface

Open your browser and navigate to:
```
http://localhost:8000
```

This will open an interactive Vue-based testing interface where you can:
- Check API health
- Convert text to speech
- Test batch operations
- View API logs

### Using cURL

#### Health Check
```bash
curl http://localhost:8000/health
```

#### Text-to-Speech (Single)
```bash
curl -X POST http://localhost:8000/tts \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Hello, this is a test of ChatTTS",
    "language": "en",
    "temperature": 0.3,
    "top_p": 0.7,
    "top_k": 20
  }' \
  --output output.mp3
```

#### Text-to-Speech (Batch)
```bash
curl -X POST http://localhost:8000/tts-batch \
  -H "Content-Type: application/json" \
  -d '["First text", "Second text", "Third text"]'
```

### Using Python Requests

```python
import requests

# Health check
response = requests.get('http://localhost:8000/health')
print(response.json())

# Text-to-speech
response = requests.post('http://localhost:8000/tts', json={
    'text': 'Hello, this is a test',
    'language': 'en',
    'temperature': 0.3,
    'top_p': 0.7,
    'top_k': 20
})

# Save audio to file
with open('output.mp3', 'wb') as f:
    f.write(response.content)

# Batch processing
response = requests.post('http://localhost:8000/tts-batch', 
    json=['Text 1', 'Text 2', 'Text 3'])
print(response.json())
```

## API Endpoints

### 1. Health Check
```
GET /health
```

Returns the current status of the API and model.

**Response:**
```json
{
  "status": "ok",
  "message": "ChatTTS API is running",
  "model_loaded": true
}
```

### 2. Root Endpoint
```
GET /
```

Returns API information and available endpoints.

### 3. Text-to-Speech (Single)
```
POST /tts
```

Converts a single text to speech and returns MP3 audio.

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

**Parameters:**
- `text` (string, required): The text to convert to speech
- `language` (string, optional): Language code ("en" or "zh"), default: "en"
- `skip_refine_text` (boolean, optional): Skip text refinement, default: false
- `temperature` (number, optional): Sampling temperature (0-1), default: 0.3
- `top_p` (number, optional): Top-p sampling (0-1), default: 0.7
- `top_k` (number, optional): Top-k sampling, default: 20

**Response:** MP3 audio file with `audio/mpeg` content type

### 4. Text-to-Speech (Batch)
```
POST /tts-batch
```

Converts multiple texts to speech.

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

### 5. API Documentation
```
GET /docs
```

Swagger UI documentation (interactive)

```
GET /redoc
```

ReDoc documentation

## Troubleshooting

### Container won't start

**Check container logs:**
```bash
docker logs chattts-api-container
```

**Common issues:**
- Port 8000 already in use: Change port mapping in docker run command
- Out of disk space: Clean up Docker images and containers
- Out of memory: Check available system memory

### API not responding

**Check if container is running:**
```bash
docker ps | grep chattts-api-container
```

**If not running, check logs:**
```bash
docker logs chattts-api-container
```

### Model download taking too long

The first run downloads large model files (~2GB). This is normal and may take 5-10 minutes depending on your internet connection.

**Monitor download progress:**
```bash
docker logs -f chattts-api-container
```

### Port already in use

If port 8000 is already in use, you can map to a different port:

```bash
docker run -d \
  --name chattts-api-container \
  -p 8001:8000 \
  chattts-api:latest
```

Then access the API at `http://localhost:8001`

### Out of memory errors

If you see memory-related errors:

1. Increase Docker memory limit
2. Stop other running containers
3. Or run with memory limit explicitly:

```bash
docker run -d \
  --name chattts-api-container \
  -p 8000:8000 \
  -m 8g \
  chattts-api:latest
```

### GPU Support

To use GPU acceleration (NVIDIA):

```bash
# Install NVIDIA Docker runtime
# Then run with GPU support
docker run -d \
  --name chattts-api-container \
  -p 8000:8000 \
  --gpus all \
  chattts-api:latest
```

### Slow generation

If audio generation is slow:
1. Check system resources (CPU, Memory, GPU)
2. Increase temperature values for faster but lower quality output
3. Consider running on a machine with better specs

## Performance Optimization

### For Development

```bash
# Run with hot reload
docker run -it \
  --name chattts-api-dev \
  -p 8000:8000 \
  -v $(pwd)/app:/app/app \
  chattts-api:latest \
  uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### For Production

```bash
# Run with multiple workers
docker run -d \
  --name chattts-api-prod \
  -p 8000:8000 \
  -e WORKERS=4 \
  chattts-api:latest
```

## Cleanup

To remove the container and image when no longer needed:

```bash
# Using the runner script
python run_docker.py clean

# Or manually
docker rm -f chattts-api-container
docker rmi chattts-api:latest

# Remove volumes (optional)
docker volume rm pytorch_cache huggingface_cache
```

## Advanced Configuration

### Environment Variables

You can set environment variables when running the container:

```bash
docker run -d \
  --name chattts-api-container \
  -p 8000:8000 \
  -e PYTHONUNBUFFERED=1 \
  -e PYTORCH_ENABLE_MPS_FALLBACK=1 \
  chattts-api:latest
```

### Custom Model Directory

To use a custom model directory:

```bash
docker run -d \
  --name chattts-api-container \
  -p 8000:8000 \
  -v /path/to/models:/app/models \
  -v pytorch_cache:/root/.cache/torch \
  -v huggingface_cache:/root/.cache/huggingface \
  chattts-api:latest
```

## Support

For issues or questions:

1. Check the troubleshooting section above
2. Review container logs: `docker logs -f chattts-api-container`
3. Visit the GitHub repository: https://github.com/2noise/ChatTTS
4. Report issues on Discord or GitHub

## License

See the main repository for license information.
