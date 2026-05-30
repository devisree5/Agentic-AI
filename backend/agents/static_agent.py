"""
Static Analysis Agent.
Performs code quality analysis using Pylint.
"""

from backend.utils.pylint_runner import run_pylint, get_pylint_score


class StaticAnalysisAgent:
    """
    Agent responsible for static code analysis using Pylint.
    Identifies code quality issues, style violations, and potential errors.
    """
    
    def __init__(self):
        """Initialize the Static Analysis Agent."""
        self.name = "StaticAnalysisAgent"
        
    def analyze(self, code: str) -> str:
        """
        Analyze Python code for issues.
        
        Args:
            code: Python source code to analyze
            
        Returns:
            Pylint output with detected issues
        """ 
        op=run_pylint(code)
        print("Static analysis completed. Output:")
        print(op)
        return op
    
    def get_score(self, pylint_output: str) -> float:
        """
        Extract code quality score from pylint output.
        
        Args:
            pylint_output: Output from pylint analysis
            
        Returns:
            Score as float (0-10), or -1 if not found
        """
        score = get_pylint_score(pylint_output)
        return score if score is not None else -1
    
    def analyze_with_details(self, code: str) -> dict:
        """
        Perform detailed analysis and return structured results.
        
        Args:
            code: Python source code to analyze
            
        Returns:
            Dictionary containing analysis results
        """
        output = self.analyze(code)
        score = self.get_score(output)
        
        return {
            "raw_output": output,
            "score": score,
            "issues_detected": "No pylint issues found" not in output
        }
