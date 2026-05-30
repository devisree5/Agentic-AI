"""
Learning Path Agent.
Suggests next topics to learn and practice questions based on errors or success.
"""

from typing import List
from backend.services.llm_service import ask_llm


class LearningAgent:
    """
    Agent responsible for generating learning suggestions and practice exercises.
    Provides personalized recommendations based on code analysis and execution results.
    """

    def __init__(self):
        """Initialize the Learning Agent."""
        self.name = "LearningAgent"

    # -----------------------------------------------------
    # SUGGEST FOR SUCCESS (Code executed successfully)
    # -----------------------------------------------------
    def suggest_for_success(self, code: str, output: str) -> str:
        """
        Generate learning suggestions after successful code execution.

        Args:
            code: The code that was executed
            output: The output from execution

        Returns:
            Learning suggestions as string (includes code examples)
        """
        prompt = f"""
Code:
{code}

Output:
{output}

Provide ONLY this format - NO extra explanations:

**NEXT TOPICS:**
- Topic 1
- Topic 2
- Topic 3

**PRACTICE CODE:**
```python
[Your optimized version of the code above - clean and simple]
```
"""

        return ask_llm(prompt)

    # -----------------------------------------------------
    # SUGGEST FOR ERROR (Code execution failed)
    # -----------------------------------------------------
    def suggest_for_error(self, code: str, error_type: str, error_message: str) -> str:
        """
        Generate learning suggestions after code execution failure.

        Args:
            code: The original code that caused the error
            error_type: Type of error (e.g., NameError, TypeError)
            error_message: Error message

        Returns:
            Learning suggestions as string (includes code examples)
        """
        prompt = f"""
Code:
{code}

Error: {error_type} - {error_message}

Provide ONLY this format:

**NEXT TOPICS:**
- Topic 1
- Topic 2
- Topic 3

**PRACTICE CODE:**
```python
[Your corrected and optimized version of the code above]
```
"""
        return ask_llm(prompt)
        prompt = f"""
Your Python code had an error!

Error Type: {error_type}
Error Message: {error_message}

Provide learning suggestions to fix this error in this EXACT format:

**LEARN THIS:**
- [Key concept to study that relates to this specific error]

**PRACTICE:**
- [1 exercise to practice fixing this type of error]

**PRACTICE CODE:**
```python
# Write the CORRECTED and OPTIMIZED version of your code
# Fix the error AND improve performance
# Keep the same functionality but make it better
[Write corrected and improved code]
```

**RESOURCES:**
- [Brief resource suggestions]

**TOPICS TO STUDY:**
- [List 2-3 specific topics related to this error]

Rules:
- Focus on fixing this specific error
- Show corrected code that also improves on the original
- Provide actionable learning steps
- Include working code example
"""

        return ask_llm(prompt)

    # -----------------------------------------------------
    # ORIGINAL SUGGEST METHOD (For backward compatibility)
    # -----------------------------------------------------
    def suggest(self, explanation: str) -> str:
        """
        Generate learning suggestions based on explanation.

        Args:
            explanation: Explanation from interpretation agent

        Returns:
            Learning suggestions as string
        """
        # Check if there are no issues (no learning needed)
        if "great job" in explanation.lower() or "no errors" in explanation.lower():
            prompt = f"""Give suggestions in this format:

**NEXT TOPICS:**
[2-3 advanced topics to learn]

**PRACTICE:**
[1 practice exercise]

**TIPS:**
[1-2 tips for better code]"""
        else:
            prompt = f"""Based on this error, give suggestions in this format:

**LEARN THIS:**
[1 key topic to study]

**PRACTICE:**
[1 exercise to try]

**RESOURCES:**
[brief resource suggestions]

Error: {explanation}"""

        return ask_llm(prompt)

    # -----------------------------------------------------
    # PRACTICE QUESTION GENERATION
    # -----------------------------------------------------
    def generate_practice_question(
        self, topic: str, difficulty: str = "beginner"
    ) -> str:
        """
        Generate a practice question for a specific topic.

        Args:
            topic: Python topic to generate question about
            difficulty: Difficulty level (beginner, intermediate, advanced)

        Returns:
            Practice question
        """
        prompt = f"Generate 1 {difficulty} Python practice question about {topic}. Include problem and hint."

        return ask_llm(prompt)

    # -----------------------------------------------------
    # TOPIC PROGRESSION
    # -----------------------------------------------------
    def suggest_topic_progression(self, current_level: str) -> str:
        """
        Suggest a progression of topics based on current skill level.

        Args:
            current_level: Current skill level (Novice, Beginner, Intermediate, Advanced)

        Returns:
            Topic progression suggestions
        """
        prompt = f"List 3 Python topics for a {current_level} student with 1 project idea each."

        return ask_llm(prompt)
