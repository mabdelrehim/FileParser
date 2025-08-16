from typing import Any, Dict, List

def construct_classification_prompt(file_content: Dict, system_message: str) -> List[Dict]:
    """
    Construct the classification prompt for the LLM based on the extracted file content.

    Args:
        file_content: The extracted content from the file.

    Returns:
        The constructed prompt string.
    """
    
    user_message_content = [
        {
            "type": "text", 
            "text": "Classify the following file given the extracted text and images if there are any.\n\nExtracted Text:\n\n" + file_content.get("text", "")
        },
    ]
    
    if len(file_content.get("images", [])) > 0:
        user_message_content += [
            {
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/{img['type']};base64,{img['data']}",
                    "detail": "low"
                }
            } for img in file_content.get("images")
        ]
    
    messages = [
        {
            "role": "system",
            "content": f"{system_message}"
        },
        {
            "role": "user",
            "content": user_message_content
        }
    ]
    
    

    return messages

def construct_extraction_prompt_invoice(file_content: Dict, system_message: str) -> List[Dict]:
    """
    Construct the extraction prompt for the LLM based on the extracted file content.

    Args:
        file_content: The extracted content from the file.

    Returns:
        The constructed prompt string.
    """

    user_message_content = [
        {
            "type": "text",
            "text": "Extract the total price paid and the company information from the following file content.\n\nFile Content:\n\n" + file_content.get("text", "")
        },
    ]

    if len(file_content.get("images", [])) > 0:
        user_message_content += [
            {
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/{img['type']};base64,{img['data']}",
                    "detail": "low"
                }
            } for img in file_content.get("images", [])
        ]

    messages = [
        {
            "role": "system",
            "content": f"{system_message}"
        },
        {
            "role": "user",
            "content": user_message_content
        }
    ]

    return messages
