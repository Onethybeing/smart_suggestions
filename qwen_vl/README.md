# Smart Suggestions - Image Quality Analysis API

An automated image quality analysis system that detects technical and aesthetic issues in images and provides enhancement suggestions using Qwen-VL.

## Features

- Automated image quality analysis
- Face detection and facial feature analysis
- Technical issue detection (blur, exposure, contrast, color balance, etc.)
- Enhancement suggestions with specific prompts for Flux
- FastAPI REST API for easy integration
- Support for both file upload and base64 image input

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Running the Inference Script

```bash
python inference.py
```

Update the `IMAGE_PATH` in `inference.py` to point to your image file.

### Running the FastAPI Server

```bash
python app.py
```

Or with uvicorn:

```bash
uvicorn app:app --reload --host 0.0.0.0 --port 8001
```

The API will be available at:
- Base URL: `http://localhost:8001`
- Interactive docs: `http://localhost:8001/docs`

## API Endpoints

### `GET /`
Health check endpoint

### `POST /analyze`
Upload an image file for analysis
- **file**: Image file (jpg, png, webp, etc.)
- **max_tokens**: Maximum tokens for response (default: 2048)
- **parse_json**: Whether to parse JSON response (default: True)

### `POST /analyze-base64`
Send a base64-encoded image for analysis
- **image_base64**: Base64 encoded image string
- **max_tokens**: Maximum tokens for response (default: 2048)
- **parse_json**: Whether to parse JSON response (default: True)

## Response Format

```json
{
  "summary": "Overall image state description",
  "metadata": {
    "face_detected": true/false,
    "faces_count": <int>,
    "blur_level": "none/mild/moderate/strong",
    "color_state": "normal/tinted/grayscale",
    "crowd_detected": true/false
  },
  "suggestions": [
    {
      "rank": 1,
      "issue": "Issue label",
      "description": "Issue description",
      "enhancement_prompt": "Enhancement instruction for Flux",
      "confidence": 0.0-1.0
    }
  ],
  "guardrail_flag": false,
  "manual_review": false
}
```

## Files

- `inference.py` - Standalone inference script
- `app.py` - FastAPI application
- `system_prompt.lua` - System prompt for the Qwen-VL model
- `requirements.txt` - Python dependencies

## License

MIT

