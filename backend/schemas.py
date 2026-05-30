"""
Pydantic schemas for request/response models.
Defines data validation for the API.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class CodeRequest(BaseModel):
    """Request model for code analysis."""

    code: str = Field(..., description="The Python code to analyze", min_length=1)
    language: str = Field(
        default="python",
        description="Programming language (currently only Python supported)",
    )


class LineExplanation(BaseModel):
    """Model for individual line explanation."""

    line_number: int = Field(..., description="Line number in the code")
    code: str = Field(..., description="The code at that line")
    explanation: str = Field(..., description="Explanation of what the line does")


class ExecutionResult(BaseModel):
    """Model for code execution results."""

    success: bool = Field(..., description="Whether execution was successful")
    output: str = Field(default="", description="Captured stdout from execution")
    error_type: Optional[str] = Field(default=None, description="Type of error if any")
    error_message: Optional[str] = Field(
        default=None, description="Error message if any"
    )


class CodeAnalysisResponse(BaseModel):
    """
    Enhanced Response model for code analysis with execution support.

    New format includes:
    - Static analysis results (pylint)
    - Execution results (output/errors)
    - Line-by-line explanations
    - Error explanations (for runtime errors)
    - Corrected code (when errors occur)
    - Learning suggestions
    - Score and level
    """

    # Static Analysis
    static_errors: str = Field(..., description="Pylint output with detected issues")

    # Execution Results
    execution_output: str = Field(
        default="", description="Program output from execution"
    )
    runtime_error: Optional[str] = Field(
        default=None, description="Runtime error if code failed"
    )
    error_type: Optional[str] = Field(default=None, description="Type of runtime error")

    # Explanations
    line_explanations: List[Dict[str, Any]] = Field(
        default_factory=list, description="Line-by-line explanations of the code"
    )
    error_explanation: Optional[str] = Field(
        default=None, description="Beginner-friendly explanation of the error"
    )

    # Corrected Code
    corrected_code: Optional[str] = Field(
        default=None, description="Corrected version of the code if errors present"
    )

    # Learning
    learning_suggestions: List[str] = Field(
        default_factory=list, description="Learning path and practice suggestions"
    )
    practice_code: Optional[str] = Field(
        default=None, description="Practice code example for learning"
    )

    # Scoring
    score: int = Field(..., description="Code quality score (0-100)")
    level: str = Field(..., description="Skill level (Beginner/Intermediate/Advanced)")


class HealthResponse(BaseModel):
    """Response model for health check endpoint."""

    status: str
    message: str
    agents_loaded: bool


# Legacy response model (kept for backward compatibility)
class LegacyCodeAnalysisResponse(BaseModel):
    """Legacy response model for backward compatibility."""

    errors: str = Field(..., description="Pylint output with detected issues")
    explanation: str = Field(..., description="Beginner-friendly explanation of errors")
    suggestions: str = Field(..., description="Learning path and practice suggestions")
    score: int = Field(..., description="Code quality score (0-100)")
    level: str = Field(..., description="Skill level (Beginner/Intermediate/Advanced)")


class DetailedScoreResponse(BaseModel):
    """Response model for detailed scoring information."""

    score: int
    level: str
    error_count: int
    warning_count: int
    convention_count: int
    pylint_raw_score: Optional[float]
