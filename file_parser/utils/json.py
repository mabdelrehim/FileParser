import json
from pathlib import Path
from typing import Dict, Any, List

def clean_metadata_for_json(metadata: Dict[str, Any]) -> Dict[str, Any]:
    """
    Clean metadata dictionary to make it JSON serializable.
    
    Args:
        metadata: Dictionary that might contain non-serializable objects
        
    Returns:
        Dictionary with only JSON-serializable values
    """
    cleaned = {}
    for key, value in metadata.items():
        try:
            # Try to serialize the value to test if it's JSON compatible
            json.dumps(value)
            cleaned[key] = value
        except (TypeError, ValueError):
            # If it can't be serialized, convert to string
            cleaned[key] = str(value)
    return cleaned


def clean_images_for_json(images: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Clean image objects to make them JSON serializable.
    
    Args:
        images: List of image dictionaries that might contain non-serializable objects
        
    Returns:
        List of dictionaries with only JSON-serializable values
    """
    cleaned_images = []
    for image in images:
        cleaned_image = {}
        for key, value in image.items():
            if key == 'image_data' and isinstance(value, bytes):
                # Convert bytes to base64 string for JSON serialization
                import base64
                cleaned_image[key] = base64.b64encode(value).decode('utf-8')
                cleaned_image[key + '_encoding'] = 'base64'
            else:
                try:
                    # Try to serialize the value to test if it's JSON compatible
                    json.dumps(value)
                    cleaned_image[key] = value
                except (TypeError, ValueError):
                    # If it can't be serialized, convert to string
                    cleaned_image[key] = str(value)
        cleaned_images.append(cleaned_image)
    return cleaned_images