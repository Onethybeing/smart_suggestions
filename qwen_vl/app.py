from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from pathlib import Path
import base64
import requests
import json
from typing import Optional
import io

# Configuration
MODAL_URL = "https://rohan-iiciitkgp--qwen-vl-h100-prod-fastapi-app.modal.run"
ENDPOINT = f"{MODAL_URL}/generate"
SYSTEM_PROMPT_PATH = Path("system_prompt.lua")

app = FastAPI(
    title="Image Quality Analysis API",
    description="API for analyzing image quality and generating enhancement suggestions",
    version="1.0.0"
)

def read_system_prompt():
    """Read the system prompt from the .lua file"""
    with open(SYSTEM_PROMPT_PATH, 'r', encoding='utf-8') as f:
        return f.read().strip()

def encode_image_from_bytes(image_bytes: bytes) -> str:
    """Encode image bytes to base64"""
    return base64.b64encode(image_bytes).decode('utf-8')

class Base64ImageRequest(BaseModel):
    image_base64: str
    max_tokens: Optional[int] = 2048
    parse_json: Optional[bool] = True

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "Image Quality Analysis API", "status": "running"}

@app.post("/analyze")
async def analyze_image(
    file: UploadFile = File(..., description="Image file to analyze"),
    max_tokens: int = 2048,
    parse_json: bool = True
):
    """
    Analyze an uploaded image and return quality analysis with enhancement suggestions.
    
    - **file**: Image file (supports common formats: jpg, png, webp, etc.)
    - **max_tokens**: Maximum tokens for the response (default: 2048)
    - **parse_json**: Whether to parse JSON response (default: True)
    """
    try:
        # Read system prompt
        system_prompt = read_system_prompt()
        
        # Read and encode image
        image_bytes = await file.read()
        base64_image = encode_image_from_bytes(image_bytes)
        
        # Prepare request payload
        payload = {
            "prompt": system_prompt,
            "images": base64_image,
            "max_tokens": max_tokens,
            "parse_json": parse_json
        }
        
        # Make API request to Modal
        response = requests.post(
            ENDPOINT,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=120
        )
        
        response.raise_for_status()
        result = response.json()
        
        return JSONResponse(content=result)
        
    except FileNotFoundError:
        raise HTTPException(
            status_code=500,
            detail=f"System prompt file not found: {SYSTEM_PROMPT_PATH}"
        )
    except requests.exceptions.RequestException as e:
        raise HTTPException(
            status_code=502,
            detail=f"Error calling inference API: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

@app.post("/analyze-base64")
async def analyze_image_base64(request: Base64ImageRequest):
    """
    Analyze an image provided as base64 string.
    
    - **image_base64**: Base64 encoded image string
    - **max_tokens**: Maximum tokens for the response (default: 2048)
    - **parse_json**: Whether to parse JSON response (default: True)
    """
    try:
        # Validate base64
        try:
            base64.b64decode(request.image_base64)
        except Exception:
            raise HTTPException(
                status_code=400,
                detail="Invalid base64 string"
            )
        
        # Read system prompt
        system_prompt = read_system_prompt()
        
        # Prepare request payload
        payload = {
            "prompt": system_prompt,
            "images": request.image_base64,
            "max_tokens": request.max_tokens,
            "parse_json": request.parse_json
        }
        
        # Make API request to Modal
        response = requests.post(
            ENDPOINT,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=120
        )
        
        response.raise_for_status()
        result = response.json()
        
        return JSONResponse(content=result)
        
    except HTTPException:
        raise
    except FileNotFoundError:
        raise HTTPException(
            status_code=500,
            detail=f"System prompt file not found: {SYSTEM_PROMPT_PATH}"
        )
    except requests.exceptions.RequestException as e:
        raise HTTPException(
            status_code=502,
            detail=f"Error calling inference API: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)

