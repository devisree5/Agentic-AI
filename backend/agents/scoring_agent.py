"""
Scoring Agent.
Evaluates code quality and assigns skill level based on pylint output.
"""

from typing import Tuple
import re


class ScoringAgent:
    """
    Agent responsible for scoring code quality and determining
    the appropriate skill level for the student.
    """

    def __init__(self):
        """Initialize the Scoring Agent."""
        self.name = "ScoringAgent"

    def score(self, pylint_output: str) -> Tuple[int, str]:
        """
        Calculate code quality score and determine skill level.

        Args:
            pylint_output: Output from pylint analysis

        Returns:
            Tuple of (score: int, level: str)
        """
        # Extract pylint rating if available
        pylint_score = self._extract_pylint_score(pylint_output)

        if pylint_score >= 0:
            # Convert pylint 10-point scale to 100-point scale
            score = int(pylint_score * 10)
        else:
            # Fallback to counting issues
            score = self._calculate_score_from_issues(pylint_output)

        # Determine skill level based on score
        level = self._determine_level(score)

        return score, level

    def _extract_pylint_score(self, output: str) -> float:
        """
        Extract pylint score from output.

        Args:
            output: Pylint output string

        Returns:
            Score as float (0-10), or -1 if not found
        """
        # Look for pattern like "Your code has been rated at X.XX/10"
        match = re.search(r"rated at (\d+\.?\d*)/10", output)
        if match:
            return float(match.group(1))

        return -1

    def _calculate_score_from_issues(self, pylint_output: str) -> int:
        """
        Calculate score based on number of issues when pylint score unavailable.

        Args:
            pylint_output: Pylint output

        Returns:
            Calculated score (0-100)
        """
        if "No pylint issues found" in pylint_output:
            return 100

        # Count different types of issues
        error_count = pylint_output.count("error:")
        warning_count = pylint_output.count("warning:")
        convention_count = pylint_output.count("convention:")

        # Reduced weighted penalty for higher scores
        deductions = (error_count * 8) + (warning_count * 3) + (convention_count * 1)

        return max(0, 100 - deductions)

    def _determine_level(self, score: int) -> str:
        """
        Determine skill level based on score.

        Args:
            score: Code quality score (0-100)

        Returns:
            Skill level string
        """
        if score >= 80:
            return "Advanced"
        elif score >= 60:
            return "Intermediate"
        elif score >= 40:
            return "Beginner"
        else:
            return "Novice"

    def get_detailed_score(self, pylint_output: str) -> dict:
        """
        Get detailed scoring information.

        Args:
            pylint_output: Pylint output

        Returns:
            Dictionary with detailed scoring information
        """
        pylint_score = self._extract_pylint_score(pylint_output)

        if pylint_score >= 0:
            score = int(pylint_score * 10)
        else:
            score = self._calculate_score_from_issues(pylint_output)

        # Count issue types
        errors = pylint_output.count("error:")
        warnings = pylint_output.count("warning:")
        conventions = pylint_output.count("convention:")

        return {
            "score": score,
            "level": self._determine_level(score),
            "error_count": errors,
            "warning_count": warnings,
            "convention_count": conventions,
            "pylint_raw_score": pylint_score,
        }
