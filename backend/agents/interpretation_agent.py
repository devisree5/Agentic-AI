"""
Interpretation Agent.
Provides error explanations and line-by-line code analysis using LLM.
"""

import re
from typing import List, Dict, Optional
from backend.services.llm_service import ask_llm


class InterpretationAgent:
    """
    Agent responsible for interpreting code errors and providing explanations.
    Uses LLM to generate beginner-friendly explanations.
    """
    
    def __init__(self):
        """Initialize the Interpretation Agent."""
        self.name = "InterpretationAgent"
        
        # Ignore low-value stylistic warnings
        self.ignore_codes = [
            "C0303",  # trailing whitespace
        ]
    
    # -----------------------------------------------------
    # CLEAN PYLINT OUTPUT
    # -----------------------------------------------------
    def _clean_pylint_output(self, pylint_output: str) -> str:
        """
        Remove unwanted pylint messages and
        convert them into line-number readable format.
        """
        
        cleaned_lines = []
        
        for line in pylint_output.splitlines():
            
            # Skip ignored codes
            if any(code in line for code in self.ignore_codes):
                continue
            
            # Extract line number + message
            # Example format:
            # file.py:4:0: C0116: Missing function docstring (missing-function-docstring)
            match = re.search(
                r":(\d+):\d+:\s+[A-Z]\d+:\s+(.*)",
                line
            )
            
            if match:
                line_number = match.group(1)
                message = match.group(2)
                cleaned_lines.append(f"Line {line_number}: {message}")
        
        # Remove duplicates
        cleaned_lines = list(dict.fromkeys(cleaned_lines))
        
        return "\n".join(cleaned_lines)
    
    # -----------------------------------------------------
    # LINE-BY-LINE EXPLANATION (NEW)
    # -----------------------------------------------------
    def explain_line_by_line(self, code: str) -> List[Dict[str, str]]:
        """
        Generate line-by-line explanations for Python code.
        
        Args:
            code: Python source code to explain
            
        Returns:
            List of dictionaries with line_number, code, and explanation
        """
        # Split code into lines
        lines = code.strip().split('\n')
        
        # Create a numbered code snippet for the prompt
        numbered_code = "\n".join(f"{i+1}: {line}" for i, line in enumerate(lines))
        
        prompt = f"""
You are an expert Python tutor for beginners. Explain the following Python code line by line.

For each line, provide:
- The line number
- The code at that line
- A clear, simple explanation of what it does

Respond in this EXACT format (one entry per line):
LINE|code|explanation

Rules:
- Keep explanations beginner-friendly
- Explain WHAT the line does, not just WHAT it IS
- Use simple vocabulary
- If a line is empty or just whitespace, skip it

CODE:
{numbered_code}
"""
        
        response = ask_llm(prompt)
        
        # Parse the response
        explanations = []
        for line in response.strip().split('\n'):
            if '|' in line:
                parts = line.split('|', 2)
                if len(parts) == 3:
                    try:
                        line_num = int(parts[0].strip())
                        code_part = parts[1].strip()
                        explanation = parts[2].strip()
                        
                        if code_part or explanation:  # Skip empty entries
                            explanations.append({
                                "line_number": line_num,
                                "code": code_part,
                                "explanation": explanation
                            })
                    except ValueError:
                        continue
        
        # If parsing failed, try a simpler approach
        if not explanations:
            explanations = self._parse_simple_response(code, response)
        
        return explanations
    
    def _parse_simple_response(self, code: str, response: str) -> List[Dict[str, str]]:
        """
        Fallback parsing for line-by-line explanations.
        """
        lines = code.strip().split('\n')
        explanations = []
        
        # Try to match response to code lines
        response_lines = response.strip().split('\n')
        
        for i, code_line in enumerate(lines):
            if not code_line.strip():
                continue
            
            # Try to find explanation for this line
            explanation = f"Line {i+1}: {code_line.strip()}"
            
            # Look for keywords in response
            for resp_line in response_lines:
                if str(i+1) in resp_line and len(resp_line) > 10:
                    explanation = resp_line
                    break
            
            explanations.append({
                "line_number": i + 1,
                "code": code_line.strip(),
                "explanation": explanation
            })
        
        return explanations
    
    # -----------------------------------------------------
    # ERROR EXPLANATION (FOR RUNTIME ERRORS)
    # -----------------------------------------------------
    def explain_error(self, code: str, error_type: str, error_message: str) -> str:
        """
        Generate beginner-friendly explanation of a runtime error.
        
        Args:
            code: The code that caused the error
            error_type: Type of error (e.g., NameError, TypeError)
            error_message: The error message
            
        Returns:
            Beginner-friendly explanation of the error
        """
        prompt = f"""
You are a friendly Python tutor for beginners. Explain this error in simple terms.

Error Type: {error_type}
Error Message: {error_message}

Original Code:
{code}

Respond in this EXACT format:

**WHAT HAPPENED:**
[Brief description of the error in simple terms]

**WHY IT HAPPENED:**
[Explain what the user did wrong in beginner-friendly language]

**HOW TO FIX IT:**
[Provide a simple solution]

Rules:
- Use simple vocabulary (no technical jargon)
- Be encouraging and friendly
- Explain the CONCEPT behind the error
- Provide a clear fix
"""
        
        return ask_llm(prompt)
    
    # -----------------------------------------------------
    # CORRECTED CODE GENERATION
    # -----------------------------------------------------
    def generate_corrected_code(self, code: str, error_type: str, error_message: str) -> str:
        """
        Generate corrected version of the code that caused an error.
        
        Args:
            code: Original code with error
            error_type: Type of error
            error_message: Error message
            
        Returns:
            Corrected code with fixes applied
        """
        prompt = f"""
You are a Python tutor. Fix the following code that has an error.

Error Type: {error_type}
Error Message: {error_message}

ORIGINAL CODE:
{code}

Respond EXACTLY in this format:

**CORRECTED CODE:**
```python
[Your fixed code here]
```

Rules:
- Keep the original logic if possible
- Fix only what's broken
- Add minimal required changes
- Return COMPLETE working code
- Use proper indentation
"""
        
        response = ask_llm(prompt)
        
        # Extract the corrected code from the response
        return self._extract_corrected_code(response)
    
    def _extract_corrected_code(self, response: str) -> str:
        """
        Extract corrected code from LLM response.
        """
        # Look for code block
        if '```python' in response:
            start = response.find('```python') + len('```python')
            end = response.find('```', start)
            if end > start:
                return response[start:end].strip()
        
        # Fallback: try to find any code-like content
        lines = response.strip().split('\n')
        code_lines = []
        in_code = False
        
        for line in lines:
            if 'corrected code' in line.lower():
                in_code = True
                continue
            if in_code:
                if line.strip() and not line.startswith('#'):
                    if '**' in line:  # End of code block marker
                        break
                    code_lines.append(line)
        
        if code_lines:
            return '\n'.join(code_lines)
        
        return response  # Return full response if extraction fails
    
    # -----------------------------------------------------
    # MAIN EXPLAIN FUNCTION (EXISTING)
    # -----------------------------------------------------
    def explain(self, code: str, pylint_output: str) -> str:
        """
        Explain pylint issues in beginner-friendly language.
        
        Args:
            code: Python source code
            pylint_output: Pylint output
            
        Returns:
            Explanation of pylint issues
        """
        
        # If no issues
        if "No pylint issues found" in pylint_output or not pylint_output.strip():
            return """
**STATUS:**
No issues found.

Your code passed all pylint checks.
Great job! Keep coding consistently.
"""
        
        # Clean pylint output
        cleaned_output = self._clean_pylint_output(pylint_output)
        
        if not cleaned_output:
            return """
**STATUS:**
No significant issues detected.

Minor formatting warnings were ignored.
"""
        
        # Prompt for LLM
        prompt = f"""
You are an expert Python tutor.

Analyze the issues below and respond EXACTLY in this format:

**ISSUES FOUND:**
[List each issue using line numbers only]

**EXPLANATION:**
[Explain each issue clearly and simply for beginners]

**CORRECTED CODE:**
[Rewrite the COMPLETE corrected version of the code properly formatted]

Rules:
- Do NOT include pylint codes like C0114
- Use only line numbers
- Do NOT mention trailing whitespace
- Provide full working corrected code
- Keep explanation beginner-friendly

ISSUES:
{cleaned_output}

ORIGINAL CODE:
{code}
"""
        
        op = ask_llm(prompt)
        
        print("\n=== Interpretation Completed ===")
        print(op)
        
        return op
    
    # -----------------------------------------------------
    # SINGLE ERROR EXPLANATION
    # -----------------------------------------------------
    def explain_single_error(self, error_message: str) -> str:
        """
        Explain a single Python error clearly for a beginner.
        
        Args:
            error_message: The error message to explain
            
        Returns:
            Explanation of the error
        """
        
        prompt = f"""
Explain this Python error clearly for a beginner.

Respond in this format:

**ERROR:**
{error_message}

**EXPLANATION:**
[Simple explanation]

**FIX:**
[How to fix it]

Error:
{error_message}
"""
        
        return ask_llm(prompt)