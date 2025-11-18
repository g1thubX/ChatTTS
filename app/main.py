import os
import sys
import logging
from typing import Optional
from io import BytesIO

import torch
import numpy as np
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

import ChatTTS

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="ChatTTS API",
    description="Text-to-Speech API powered by ChatTTS",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

chat = None


class TextToSpeechRequest(BaseModel):
    text: str
    language: Optional[str] = "en"
    skip_refine_text: bool = False
    temperature: float = 0.3
    top_p: float = 0.7
    top_k: int = 20


class TextToSpeechResponse(BaseModel):
    status: str
    message: str


@app.on_event("startup")
async def startup_event():
    global chat
    logger.info("Initializing ChatTTS model...")
    try:
        chat = ChatTTS.Chat(logger=logger)
        if chat.load(source="local"):
            logger.info("ChatTTS model loaded successfully")
        else:
            logger.error("Failed to load ChatTTS model from local source, trying huggingface...")
            if not chat.load(source="huggingface"):
                logger.error("Failed to load ChatTTS model")
                raise RuntimeError("Failed to load ChatTTS model")
    except Exception as e:
        logger.error(f"Error during startup: {e}")
        raise


@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "message": "ChatTTS API is running",
        "model_loaded": chat is not None and chat.has_loaded()
    }


@app.post("/tts")
async def text_to_speech(request: TextToSpeechRequest):
    """
    Convert text to speech.
    
    Returns MP3 audio data.
    """
    if chat is None or not chat.has_loaded():
        raise HTTPException(status_code=503, detail="Model not loaded yet")
    
    if not request.text or len(request.text.strip()) == 0:
        raise HTTPException(status_code=400, detail="Text cannot be empty")
    
    try:
        logger.info(f"Processing text: {request.text}")
        
        params_infer_code = ChatTTS.Chat.InferCodeParams(
            temperature=request.temperature,
            top_P=request.top_p,
            top_K=request.top_k,
        )
        
        wavs = chat.infer(
            request.text,
            skip_refine_text=request.skip_refine_text,
            params_infer_code=params_infer_code,
            use_decoder=True
        )
        
        if not wavs or len(wavs) == 0:
            raise HTTPException(status_code=500, detail="Failed to generate audio")
        
        wav = wavs[0]
        
        import torchaudio
        wav_tensor = torch.from_numpy(wav).unsqueeze(0)
        
        wav_buffer = BytesIO()
        torchaudio.save(wav_buffer, wav_tensor, 24000, format="mp3")
        wav_buffer.seek(0)
        
        return StreamingResponse(
            iter([wav_buffer.getvalue()]),
            media_type="audio/mpeg",
            headers={"Content-Disposition": "attachment; filename=output.mp3"}
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error during TTS inference: {e}")
        raise HTTPException(status_code=500, detail=f"Error during TTS inference: {str(e)}")


@app.post("/tts-batch")
async def text_to_speech_batch(texts: list[str]):
    """
    Convert multiple texts to speech.
    
    Returns a JSON response with status information.
    """
    if chat is None or not chat.has_loaded():
        raise HTTPException(status_code=503, detail="Model not loaded yet")
    
    if not texts or len(texts) == 0:
        raise HTTPException(status_code=400, detail="Text list cannot be empty")
    
    try:
        logger.info(f"Processing batch of {len(texts)} texts")
        
        wavs = chat.infer(
            texts,
            use_decoder=True
        )
        
        if not wavs or len(wavs) == 0:
            raise HTTPException(status_code=500, detail="Failed to generate audio")
        
        logger.info(f"Successfully generated {len(wavs)} audio samples")
        
        return {
            "status": "success",
            "message": f"Successfully generated {len(wavs)} audio samples",
            "count": len(wavs)
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error during batch TTS inference: {e}")
        raise HTTPException(status_code=500, detail=f"Error during batch TTS inference: {str(e)}")


@app.get("/")
async def root():
    return {
        "name": "ChatTTS API",
        "version": "1.0.0",
        "description": "Text-to-Speech API powered by ChatTTS",
        "endpoints": {
            "GET /health": "Health check",
            "POST /tts": "Convert text to speech",
            "POST /tts-batch": "Convert multiple texts to speech",
            "GET /docs": "API documentation (Swagger UI)",
            "GET /redoc": "ReDoc documentation"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
