"""
Static Analysis Utility - Pylint Runner.
Executes pylint analysis on Python code and returns results.
"""

import subprocess
import tempfile
import os
from typing import Optional


def run_pylint(code: str) -> str:
    """
    Run pylint analysis on the given Python code.
    
    Args:
        code: Python source code to analyze
        
    Returns:
        Pylint output as string (including errors, warnings, and score)
    """
    if not code or not code.strip():
        return "No code provided for analysis."
    
    # Create a temporary file for pylint analysis
    with tempfile.NamedTemporaryFile(delete=False, suffix=".py", mode='w', encoding='utf-8') as f:
        f.write(code)
        filename = f.name
    
    try:
        # Run pylint with text output format
        result = subprocess.run(
            ["pylint", filename, "--output-format=text", "--disable=import-error"],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        output = result.stdout if result.stdout else result.stderr
        
        # If no issues found, pylint might not output anything
        if not output.strip():
            output = "No pylint issues found. Your code looks good!"
        print("Pylint analysis completed. Output:")
        print(output) 
        return output
        
    except subprocess.TimeoutExpired:
        return "Pylint analysis timed out. Please simplify your code."
    except FileNotFoundError:
        return "Error: Pylint is not installed. Please install pylint: pip install pylint"
    except Exception as e:
        return f"Error running pylint analysis: {str(e)}"
    finally:
        # Clean up temporary file
        try:
            os.unlink(filename)
        except:
            pass


def get_pylint_score(output: str) -> Optional[float]:
    """
    Extract pylint score from output.
    
    Args:
        output: Pylint output string
        
    Returns:
        Score as float if found, None otherwise
    """
    import re
    
    # Look for pattern like "Your code has been rated at X.XX/10"
    match = re.search(r'rated at (\d+\.?\d*)/10', output)
    if match:
        return float(match.group(1))
    
    return None
