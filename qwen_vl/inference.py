import base64
import requests
import json
from pathlib import Path

# Configuration
MODAL_URL = "https://rohan-iiciitkgp--qwen-vl-h100-prod-fastapi-app.modal.run"
ENDPOINT = f"{MODAL_URL}/generate"
SYSTEM_PROMPT_PATH = Path("system_prompt.lua")
IMAGE_PATH = Path(r"C:\Users\soura\qwen_vl\download (8).jpg")

def read_system_prompt():
    """Read the system prompt from the .lua file"""
    with open(SYSTEM_PROMPT_PATH, 'r', encoding='utf-8') as f:
        return f.read().strip()

def encode_image(image_path):
    """Encode image to base64"""
    with open(image_path, 'rb') as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

def main():
    # Read system prompt
    print("Reading system prompt...")
    system_prompt = read_system_prompt()
    print(f"System prompt loaded ({len(system_prompt)} characters)")
    
    # Encode image
    print(f"Encoding image: {IMAGE_PATH}")
    if not IMAGE_PATH.exists():
        raise FileNotFoundError(f"Image not found: {IMAGE_PATH}")
    
    base64_image = encode_image(IMAGE_PATH)
    print(f"Image encoded ({len(base64_image)} characters)")
    
    # Prepare request
    payload = {
        "prompt": system_prompt,
        "images": base64_image,  # Can be a string or array of strings
        "max_tokens": 2048,
        "parse_json": True
    }
    
    # Make API request
    print(f"\nSending request to {ENDPOINT}...")
    try:
        response = requests.post(
            ENDPOINT,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=120  # 2 minute timeout for inference
        )
        
        response.raise_for_status()
        
        # Print response
        result = response.json()
        print("\n" + "="*80)
        print("API Response:")
        print("="*80)
        print(json.dumps(result, indent=2))
        print("="*80)
        
        # Save response to file
        output_file = Path("inference_result.json")
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2)
        print(f"\nResponse saved to: {output_file}")
        
    except requests.exceptions.RequestException as e:
        print(f"\nError making request: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Status code: {e.response.status_code}")
            print(f"Response: {e.response.text}")
        raise

if __name__ == "__main__":
    main()

