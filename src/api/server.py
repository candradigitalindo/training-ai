"""
FastAPI server untuk AI Coding Assistant inference
"""
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from typing import Optional, List, AsyncGenerator
import asyncio
import uvicorn
import time
from src.models.model import CodingAssistantModel
from src.utils.logger import log
from src.utils.config import get_config

# Initialize FastAPI app
app = FastAPI(
    title="AI Coding Assistant API",
    description="API untuk AI Assistant yang membantu dalam programming",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global model instance
model = None
config = get_config()


class GenerationRequest(BaseModel):
    """Request model untuk code generation"""
    prompt: str = Field(..., description="Prompt atau instruksi untuk generate code")
    max_new_tokens: int = Field(512, description="Maksimal token yang di-generate", ge=1, le=2048)
    temperature: float = Field(0.7, description="Sampling temperature", ge=0.0, le=2.0)
    top_p: float = Field(0.95, description="Nucleus sampling parameter", ge=0.0, le=1.0)
    top_k: int = Field(50, description="Top-k sampling parameter", ge=0, le=100)
    repetition_penalty: float = Field(1.1, description="Penalti untuk token berulang", ge=1.0, le=2.0)
    stream: bool = Field(False, description="Apakah response di-stream")


class GenerationResponse(BaseModel):
    """Response model untuk code generation"""
    generated_text: str = Field(..., description="Hasil generated text")
    prompt: str = Field(..., description="Prompt yang digunakan")
    generation_time: float = Field(..., description="Waktu generation dalam detik")
    tokens_generated: int = Field(..., description="Jumlah token yang di-generate")


class HealthResponse(BaseModel):
    """Response untuk health check"""
    status: str
    model_loaded: bool
    model_name: Optional[str] = None


@app.on_event("startup")
async def startup_event():
    """Load model saat server startup"""
    global model
    
    log.info("Starting AI Coding Assistant API server...")
    
    try:
        # Load model
        model_path = config.get('model.base_model')
        log.info(f"Loading model: {model_path}")
        
        model = CodingAssistantModel(
            model_name=model_path,
            load_in_4bit=True,
            use_lora=False  # For inference, load merged model
        )
        
        log.info("Model loaded successfully")
    except Exception as e:
        log.error(f"Error loading model: {e}")
        model = None


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup saat server shutdown"""
    log.info("Shutting down server...")


@app.get("/", response_model=dict)
async def root():
    """Root endpoint"""
    return {
        "message": "AI Coding Assistant API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy" if model is not None else "unhealthy",
        model_loaded=model is not None,
        model_name=model.model_name if model else None
    )


@app.post("/generate", response_model=GenerationResponse)
async def generate_code(request: GenerationRequest):
    """
    Generate code dari prompt
    
    Args:
        request: GenerationRequest dengan prompt dan parameters
        
    Returns:
        GenerationResponse dengan generated code
    """
    if model is None:
        raise HTTPException(status_code=503, detail="Model belum dimuat")
    
    try:
        log.info(f"Generating code untuk prompt: {request.prompt[:100]}...")
        
        start_time = time.time()
        
        # Generate
        generated_text = model.generate(
            prompt=request.prompt,
            max_new_tokens=request.max_new_tokens,
            temperature=request.temperature,
            top_p=request.top_p,
            top_k=request.top_k,
            repetition_penalty=request.repetition_penalty
        )
        
        generation_time = time.time() - start_time
        
        # Hitung jumlah token (approximate)
        tokens_generated = len(model.tokenizer.encode(generated_text))
        
        log.info(f"Generation selesai dalam {generation_time:.2f}s, {tokens_generated} tokens")
        
        return GenerationResponse(
            generated_text=generated_text,
            prompt=request.prompt,
            generation_time=generation_time,
            tokens_generated=tokens_generated
        )
        
    except Exception as e:
        log.error(f"Error during generation: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/generate-stream")
async def generate_code_stream(request: GenerationRequest):
    """
    Generate code dengan streaming response
    
    Args:
        request: GenerationRequest dengan prompt dan parameters
        
    Returns:
        StreamingResponse dengan generated code
    """
    if model is None:
        raise HTTPException(status_code=503, detail="Model belum dimuat")
    
    async def generate_stream() -> AsyncGenerator[str, None]:
        """Generator untuk streaming response"""
        try:
            # TODO: Implement actual streaming generation
            # Untuk sekarang, kita simulate dengan chunking
            
            generated_text = model.generate(
                prompt=request.prompt,
                max_new_tokens=request.max_new_tokens,
                temperature=request.temperature,
                top_p=request.top_p,
                top_k=request.top_k,
                repetition_penalty=request.repetition_penalty
            )
            
            # Stream chunks
            chunk_size = 10
            words = generated_text.split()
            
            for i in range(0, len(words), chunk_size):
                chunk = " ".join(words[i:i+chunk_size])
                yield f"data: {chunk}\n\n"
                await asyncio.sleep(0.1)  # Simulate streaming delay
            
            yield "data: [DONE]\n\n"
            
        except Exception as e:
            log.error(f"Error during streaming generation: {e}")
            yield f"data: ERROR: {str(e)}\n\n"
    
    return StreamingResponse(
        generate_stream(),
        media_type="text/event-stream"
    )


@app.post("/code-review")
async def review_code(request: GenerationRequest):
    """
    Review code dan berikan saran
    
    Args:
        request: GenerationRequest dengan code untuk di-review
        
    Returns:
        GenerationResponse dengan code review
    """
    if model is None:
        raise HTTPException(status_code=503, detail="Model belum dimuat")
    
    # Format prompt untuk code review
    review_prompt = f"""### Instruksi:
Review code berikut dan berikan saran perbaikan. Fokus pada:
1. Code quality dan best practices
2. Potential bugs atau issues
3. Performance optimization
4. Readability dan maintainability

### Code:
{request.prompt}

### Review:
"""
    
    try:
        start_time = time.time()
        
        generated_text = model.generate(
            prompt=review_prompt,
            max_new_tokens=request.max_new_tokens,
            temperature=request.temperature,
            top_p=request.top_p,
            top_k=request.top_k,
            repetition_penalty=request.repetition_penalty
        )
        
        generation_time = time.time() - start_time
        tokens_generated = len(model.tokenizer.encode(generated_text))
        
        return GenerationResponse(
            generated_text=generated_text,
            prompt=request.prompt,
            generation_time=generation_time,
            tokens_generated=tokens_generated
        )
        
    except Exception as e:
        log.error(f"Error during code review: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/explain-code")
async def explain_code(request: GenerationRequest):
    """
    Jelaskan code
    
    Args:
        request: GenerationRequest dengan code untuk dijelaskan
        
    Returns:
        GenerationResponse dengan penjelasan
    """
    if model is None:
        raise HTTPException(status_code=503, detail="Model belum dimuat")
    
    explain_prompt = f"""### Instruksi:
Jelaskan code berikut dengan detail. Sertakan:
1. Apa yang dilakukan code ini
2. Bagaimana cara kerjanya
3. Use case atau contoh penggunaan

### Code:
{request.prompt}

### Penjelasan:
"""
    
    try:
        start_time = time.time()
        
        generated_text = model.generate(
            prompt=explain_prompt,
            max_new_tokens=request.max_new_tokens,
            temperature=request.temperature,
            top_p=request.top_p,
            top_k=request.top_k,
            repetition_penalty=request.repetition_penalty
        )
        
        generation_time = time.time() - start_time
        tokens_generated = len(model.tokenizer.encode(generated_text))
        
        return GenerationResponse(
            generated_text=generated_text,
            prompt=request.prompt,
            generation_time=generation_time,
            tokens_generated=tokens_generated
        )
        
    except Exception as e:
        log.error(f"Error during code explanation: {e}")
        raise HTTPException(status_code=500, detail=str(e))


def start_server(
    host: str = None,
    port: int = None,
    reload: bool = False
):
    """
    Start FastAPI server
    
    Args:
        host: Host address
        port: Port number
        reload: Auto-reload on code changes
    """
    if host is None:
        host = config.get('api.host', '0.0.0.0')
    if port is None:
        port = config.get('api.port', 8000)
    
    log.info(f"Starting server on {host}:{port}")
    
    uvicorn.run(
        "src.api.server:app",
        host=host,
        port=port,
        reload=reload,
        log_level="info"
    )


if __name__ == "__main__":
    start_server(reload=True)
