"""
FastAPI Main Application.
Agentic AI Code Tutor - Backend Server.

This is the main entry point for the multi-agent code tutoring system.
Enhanced with dynamic code execution and step-by-step explanations.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List, Optional
import sys
import os
import re

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.agents.static_agent import StaticAnalysisAgent
from backend.agents.execution_agent import ExecutionAgent
from backend.agents.interpretation_agent import InterpretationAgent
from backend.agents.learning_agent import LearningAgent
from backend.agents.scoring_agent import ScoringAgent
from backend.services.llm_service import test_api_connection
from backend.config import Config
from backend.schemas import CodeRequest, CodeAnalysisResponse, HealthResponse


# Initialize FastAPI app
app = FastAPI(
    title="Agentic AI Code Tutor",
    description="""
    ## Multi-Agent AI System for Beginner Programmers
    
    This is a research-level code tutoring system with five specialized agents:
    
    1. **Static Analysis Agent** - Analyzes code using Pylint
    2. **Execution Agent** - Safely executes Python code in sandbox
    3. **Error Interpretation Agent** - Explains errors in beginner-friendly language
    4. **Learning Path Agent** - Suggests next topics and practice exercises
    5. **Scoring Agent** - Evaluates code quality and assigns skill levels
    
    ### Features
    - Dynamic code execution with timeout protection
    - Line-by-line code explanations
    - Runtime error detection and explanations
    - Corrected code generation
    - Personalized learning suggestions
    
    ### IEEE Research Novelty
    - Multi-Agent Architecture for Educational AI
    - Automated Code Quality Assessment
    - Personalized Learning Path Generation
    - Safe Dynamic Code Execution
    """,
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize all agents
static_agent = StaticAnalysisAgent()
execution_agent = ExecutionAgent()
interpret_agent = InterpretationAgent()
learning_agent = LearningAgent()
scoring_agent = ScoringAgent()


@app.get("/", tags=["Root"])
def root():
    """Root endpoint with API information."""
    return {
        "message": "Welcome to Agentic AI Code Tutor v2.0",
        "version": "2.0.0",
        "docs": "/docs",
        "architecture": "Multi-Agent System with Execution",
        "features": [
            "Static Analysis (Pylint)",
            "Dynamic Execution (Sandboxed)",
            "Line-by-line Explanations",
            "Error Explanations",
            "Corrected Code Generation",
            "Learning Path Suggestions",
        ],
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
def health_check():
    """Health check endpoint to verify API and agents are working."""

    # Test LLM API connection
    api_success, api_message = test_api_connection()

    return HealthResponse(
        status="healthy" if api_success else "degraded",
        message=api_message,
        agents_loaded=True,
    )


@app.post("/analyze", response_model=CodeAnalysisResponse, tags=["Analysis"])
def analyze_code(req: CodeRequest):
    """
    Analyze Python code using the enhanced multi-agent system.

    This endpoint coordinates five agents:
    1. Static Analysis (Pylint) - Finds code quality issues
    2. Execution Agent - Safely runs the code and captures output/errors
    3. Interpretation (LLM) - Explains code line-by-line or error
    4. Learning Path (LLM) - Suggests what to learn next
    5. Scoring (Rule Engine) - Calculates quality score

    Args:
        req: CodeRequest with code and language

    Returns:
        CodeAnalysisResponse with comprehensive analysis results
    """
    try:
        # Validate request
        if not req.code or not req.code.strip():
            raise HTTPException(status_code=400, detail="Code cannot be empty")

        if req.language.lower() != "python":
            raise HTTPException(
                status_code=400, detail="Only Python language is currently supported"
            )

        print("=" * 60)
        print("RECEIVED CODE FOR ANALYSIS:")
        print("=" * 60)
        print(req.code)
        print("=" * 60)

        # ============================================
        # STEP 1: Static Analysis (Pylint)
        # ============================================
        print("\n[STEP 1] Running Static Analysis...")
        pylint_output = static_agent.analyze(req.code)
        print(
            f"Static analysis complete. Issues found: {'Yes' if 'No pylint issues found' not in pylint_output else 'No'}"
        )

        # ============================================
        # STEP 2: Execute Code Safely
        # ============================================
        print("\n[STEP 2] Executing Code Safely...")
        execution_result = execution_agent.execute_with_details(req.code)

        execution_output = execution_result.get("output", "")
        runtime_error = None
        error_type = None

        if not execution_result["success"]:
            runtime_error = execution_result.get("error_message", "Unknown error")
            error_type = execution_result.get("error_type", "UnknownError")
            print(f"Execution failed: {error_type} - {runtime_error}")
        else:
            print(f"Execution successful. Output: {execution_output[:100]}...")

        # ============================================
        # STEP 3: Generate Explanations
        # ============================================
        print("\n[STEP 3] Generating Explanations...")

        line_explanations = []
        error_explanation = None
        corrected_code = None

        if execution_result["success"]:
            # Code executed successfully - generate line-by-line explanations
            print("Generating line-by-line explanations...")
            line_explanations = interpret_agent.explain_line_by_line(req.code)
            print(f"Generated {len(line_explanations)} line explanations")
        else:
            # Code failed - generate error explanation and corrected code
            print(f"Generating error explanation for {error_type}...")
            error_explanation = interpret_agent.explain_error(
                req.code, error_type or "UnknownError", runtime_error or "Unknown error"
            )

            print("Generating corrected code...")
            corrected_code = interpret_agent.generate_corrected_code(
                req.code, error_type or "UnknownError", runtime_error or "Unknown error"
            )

        # ============================================
        # STEP 4: Learning Suggestions
        # ============================================
        print("\n[STEP 4] Generating Learning Suggestions...")

        # Determine what to base suggestions on
        if execution_result["success"]:
            # Successful execution - suggest next topics
            learning_suggestions_text = learning_agent.suggest_for_success(
                req.code, execution_output
            )
        else:
            # Failed execution - suggest topics based on error
            learning_suggestions_text = learning_agent.suggest_for_error(
                req.code, error_type or "Unknown", runtime_error or ""
            )

        # Convert string to list
        learning_suggestions = _parse_suggestions_from_text(learning_suggestions_text)

        # Extract practice code from the LLM response
        practice_code = _extract_practice_code(learning_suggestions_text)

        print(f"Generated {len(learning_suggestions)} learning suggestions")

        # ============================================
        # STEP 5: Calculate Score
        # ============================================
        print("\n[STEP 5] Calculating Score...")

        # Combine pylint and execution results for scoring
        combined_output = pylint_output
        if runtime_error:
            combined_output += f"\nRuntime Error: {error_type}: {runtime_error}"

        score, level = scoring_agent.score(combined_output)

        # Adjust score based on execution success
        if not execution_result["success"]:
            # Reduce score for runtime errors
            score = max(0, score - 10)

        # Re-determine level based on final score
        if score >= 80:
            level = "Advanced"
        elif score >= 60:
            level = "Intermediate"
        elif score >= 40:
            level = "Beginner"
        else:
            level = "Novice"

        print(f"Score: {score}/100, Level: {level}")
        print("\n" + "=" * 60)

        # ============================================
        # Return Comprehensive Response
        # ============================================
        return CodeAnalysisResponse(
            # Static Analysis
            static_errors=pylint_output,
            # Execution Results
            execution_output=execution_output,
            runtime_error=runtime_error,
            error_type=error_type,
            # Explanations
            line_explanations=line_explanations,
            error_explanation=error_explanation,
            # Corrected Code
            corrected_code=corrected_code,
            # Learning
            learning_suggestions=learning_suggestions,
            practice_code=practice_code,
            # Scoring
            score=score,
            level=level,
        )

    except HTTPException:
        raise
    except Exception as e:
        print(f"Analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


def _parse_suggestions(suggestions_text: str) -> list:
    """Parse suggestions text into a list of strings."""
    suggestions = []

    # Try to extract from markdown format
    lines = suggestions_text.split("\n")
    capture = False
    current_section = ""

    for line in lines:
        if "**" in line:
            capture = True
            current_section = line
            continue
        if capture and line.strip():
            # Clean the line
            cleaned = line.strip().lstrip("-").strip()
            if cleaned and len(cleaned) > 2:
                suggestions.append(cleaned)

    # If no suggestions captured, add the whole text
    if not suggestions and suggestions_text.strip():
        suggestions.append(suggestions_text.strip())

    return suggestions[:5]  # Limit to 5 suggestions


# Helper function to parse suggestions (used in analyze_code)
def _parse_suggestions_from_text(suggestions_text: str) -> List[str]:
    """Parse suggestions text into a list of strings."""
    suggestions = []

    # Try to extract from markdown format
    lines = suggestions_text.split("\n")
    capture = False

    for line in lines:
        if "**" in line:
            capture = True
            continue
        if capture and line.strip():
            # Clean the line
            cleaned = line.strip().lstrip("-").strip()
            if cleaned and len(cleaned) > 2:
                suggestions.append(cleaned)

    # If no suggestions captured, add the whole text
    if not suggestions and suggestions_text.strip():
        suggestions.append(suggestions_text.strip())

    return suggestions[:5]  # Limit to 5 suggestions


def _extract_practice_code(suggestions_text: str) -> Optional[str]:
    """Extract practice code from the LLM response."""
    if not suggestions_text:
        return None

    code_block_pattern = r"\*\*PRACTICE CODE:\*\*\s*```python\n([\s\S]*?)```"
    match = re.search(code_block_pattern, suggestions_text)
    if match:
        return match.group(1).strip()

    code_pattern = r"```python\n([\s\S]*?)```"
    match = re.search(code_pattern, suggestions_text)
    if match:
        return match.group(1).strip()

    return None


@app.get("/agents/status", tags=["Agents"])
def get_agent_status():
    """Get status of all agents in the system."""
    return {
        "agents": {
            "static_analysis": {
                "name": static_agent.name,
                "status": "active",
                "function": "Pylint-based code analysis",
            },
            "execution": {
                "name": execution_agent.name,
                "status": "active",
                "function": "Sandboxed code execution with 2s timeout",
            },
            "interpretation": {
                "name": interpret_agent.name,
                "status": "active",
                "function": "Line-by-line explanations and error analysis",
            },
            "learning_path": {
                "name": learning_agent.name,
                "status": "active",
                "function": "Personalized learning suggestions",
            },
            "scoring": {
                "name": scoring_agent.name,
                "status": "active",
                "function": "Code quality scoring and level assessment",
            },
        },
        "llm_provider": "Bytez SDK (OpenAI GPT-4o-mini)",
        "model": Config.BYTEZ_MODEL,
    }


@app.post("/execute", tags=["Execution"])
def execute_code(req: CodeRequest):
    """
    Execute Python code without static analysis.
    Useful for testing code execution separately.
    """
    try:
        if not req.code or not req.code.strip():
            raise HTTPException(status_code=400, detail="Code cannot be empty")

        result = execution_agent.execute_with_details(req.code)

        return {
            "success": result["success"],
            "output": result["output"],
            "error_type": result["error_type"],
            "error_message": result["error_message"],
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/explain-lines", tags=["Explanation"])
def explain_lines(req: CodeRequest):
    """Get line-by-line explanations without full analysis."""
    try:
        if not req.code or not req.code.strip():
            raise HTTPException(status_code=400, detail="Code cannot be empty")

        explanations = interpret_agent.explain_line_by_line(req.code)

        return {"explanations": explanations}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/explain-error", tags=["Explanation"])
def explain_error_endpoint(req: CodeRequest):
    """Explain a runtime error in the code."""
    try:
        # First execute to get the error
        result = execution_agent.execute_with_details(req.code)

        if result["success"]:
            return {
                "message": "Code executed successfully, no error to explain",
                "output": result["output"],
            }

        # Generate explanation
        explanation = interpret_agent.explain_error(
            req.code,
            result["error_type"] or "UnknownError",
            result["error_message"] or "Unknown error",
        )

        corrected = interpret_agent.generate_corrected_code(
            req.code,
            result["error_type"] or "UnknownError",
            result["error_message"] or "Unknown error",
        )
        print(f"Generated corrected code:\n{corrected}")

        return {
            "error_type": result["error_type"],
            "error_message": result["error_message"],
            "explanation": explanation,
            "corrected_code": corrected,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/score-details", tags=["Analysis"])
def get_detailed_score(req: CodeRequest):
    """Get detailed scoring information without full analysis."""
    try:
        pylint_output = static_agent.analyze(req.code)
        execution_result = execution_agent.execute_with_details(req.code)

        # Combine outputs
        combined = pylint_output
        if not execution_result["success"]:
            combined += f"\nRuntime Error: {execution_result.get('error_type')}: {execution_result.get('error_message')}"

        detailed = scoring_agent.get_detailed_score(combined)

        return detailed

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    # Validate configuration
    if not Config.validate():
        print("Warning: Please configure BYTEZ_API_KEY in .env file")

    print(f"Starting Agentic AI Code Tutor v2.0 on {Config.HOST}:{Config.PORT}")
    print("Features: Static Analysis + Dynamic Execution + Line-by-line Explanations")
    uvicorn.run(app, host=Config.HOST, port=Config.PORT)
