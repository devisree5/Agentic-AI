"""
LLM Service - Mistral AI Integration.
Handles all communication with Mistral AI for AI-powered explanations.
"""

from openai import OpenAI
from typing import Optional, Dict, List
from backend.config import Config


# Initialize OpenAI client with Mistral API
client = OpenAI(
    api_key="xQx7oqyuhvHMICOlG7t8IVqvxd32FLWt",
    base_url="https://api.mistral.ai/v1/"
)


# ==============================
# AI CALL (MISTRAL)
# ==============================

def call_ai(messages: List[Dict]) -> str:
    try:
        response = client.chat.completions.create(
            model="mistral-small-latest",
            messages=messages,
            max_tokens=500,
            temperature=0.7
        )

        print("Raw AI response:", response)

        return response.choices[0].message.content.strip()

    except Exception as e:
        print("Error:", e)
        return ""


def ask_llm(prompt: str, temperature: float = None, max_tokens: int = None) -> str:
    """
    Send a prompt to Mistral AI and get a response.
    
    Args:
        prompt: The prompt to send to the LLM
        temperature: Sampling temperature (0.0 to 1.0)
        max_tokens: Maximum tokens in response
        
    Returns:
        LLM response as string
    """
    if temperature is None:
        temperature = Config.TEMPERATURE
    if max_tokens is None:
        max_tokens = Config.MAX_TOKENS
    
    messages = [{"role": "user", "content": prompt}]
    return call_ai(messages)


def ask_llm_with_context(context: dict, prompt: str) -> str:
    """
    Send a prompt with system context to Mistral AI.
    
    Args:
        context: Dictionary containing context information
        prompt: The prompt to send to the LLM
        
    Returns:
        LLM response as string
    """
    # Build enhanced prompt with context
    enhanced_prompt = f"""
Context:
{chr(10).join([f"- {k}: {v}" for k, v in context.items()])}

{prompt}
"""
    
    return ask_llm(enhanced_prompt)


# Test function to verify API connection
def test_api_connection() -> tuple[bool, str]:
    """
    Test if Mistral AI is properly configured.
    
    Returns:
        Tuple of (success: bool, message: str)
    """
    try:
        response = call_ai([{"role": "user", "content": "Say 'API is working' in 3 words"}])
        
        if response:
            return True, f"API connected successfully. Test response: {response}"
        else:
            return False, "API returned empty response"
            
    except Exception as e:
        return False, f"API connection failed: {str(e)}"
