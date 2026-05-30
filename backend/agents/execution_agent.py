"""
Execution Agent.
Safely executes Python code in a sandboxed environment with timeout protection.
"""

import io
import sys
import traceback
import threading
import queue
from typing import Tuple, Optional, List, Dict


class ExecutionAgent:
    """
    Agent responsible for safely executing Python code in a sandboxed environment.
    
    Security measures:
    - Disabled: file operations, os module, subprocess, network access
    - Execution timeout: 2 seconds
    - Restricted globals to prevent dangerous operations
    """
    
    def __init__(self):
        """Initialize the Execution Agent."""
        self.name = "ExecutionAgent"
        self.timeout_seconds = 2
        
        # Modules to block for security
        self.blocked_modules = {
            'os', 'sys', 'subprocess', 'multiprocessing', 'threading',
            'socket', 'urllib', 'requests', 'http', 'ftplib', 'smtplib',
            'glob', 'shutil', 'pathlib', 'tempfile', 'zipfile',
            'pickle', 'marshal', 'ctypes', 'importlib', 'builtins'
        }
    
    def _create_safe_globals(self) -> dict:
        """
        Create a restricted globals dictionary that blocks dangerous operations.
        
        Returns:
            Dictionary with safe builtins and restricted modules
        """
        # Safe builtins only
        safe_builtins = {
            'print': print,
            'len': len,
            'str': str,
            'int': int,
            'float': float,
            'bool': bool,
            'list': list,
            'dict': dict,
            'tuple': tuple,
            'set': set,
            'range': range,
            'enumerate': enumerate,
            'zip': zip,
            'map': map,
            'filter': filter,
            'sorted': sorted,
            'reversed': reversed,
            'sum': sum,
            'min': min,
            'max': max,
            'abs': abs,
            'round': round,
            'input': None,  # Disabled - blocks interactive input
            'open': None,  # Disabled - blocks file operations
            'exit': None,  # Disabled - blocks program exit
            'quit': None,  # Disabled - blocks program exit
        }
        
        # Create safe modules (stub out dangerous functions)
        class SafeModule:
            def __getattr__(self, name):
                return lambda *args, **kwargs: (_ for _ in ()).throw(
                    RuntimeError(f"Module function '{name}' is disabled for security")
                )
        
        safe_globals = {
            '__builtins__': safe_builtins,
            '__name__': '__main__',
        }
        
        # Add safe mathematical functions
        safe_globals['math'] = __import__('math', fromlist=['pi', 'e', 'sqrt', 'sin', 'cos', 'tan', 'log', 'floor', 'ceil'])
        safe_globals['random'] = __import__('random', fromlist=['randint', 'random', 'choice', 'shuffle'])
        safe_globals['json'] = __import__('json', fromlist=['dumps', 'loads'])
        
        return safe_globals
    
    def _execute_code(self, code: str, stdout_capture: io.StringIO, result_queue: queue.Queue):
        """Execute code in a separate thread."""
        try:
            # Create safe globals
            safe_globals = self._create_safe_globals()
            
            # Override print to capture output
            def safe_print(*args, **kwargs):
                sep = kwargs.get('sep', ' ')
                end = kwargs.get('end', '\n')
                file = kwargs.get('file', stdout_capture)
                file.write(sep.join(str(a) for a in args) + end)
            
            safe_globals['print'] = safe_print
            
            # Execute the code
            exec(code, safe_globals)
            
            result_queue.put(("success", None))
            
        except TimeoutError:
            result_queue.put(("timeout", None))
        except SyntaxError as e:
            result_queue.put(("syntax", f"SyntaxError: {e.msg} (line {e.lineno})"))
        except NameError as e:
            result_queue.put(("name", str(e)))
        except TypeError as e:
            result_queue.put(("type", str(e)))
        except IndexError as e:
            result_queue.put(("index", str(e)))
        except KeyError as e:
            result_queue.put(("key", str(e)))
        except ValueError as e:
            result_queue.put(("value", str(e)))
        except ZeroDivisionError as e:
            result_queue.put(("zerodiv", str(e)))
        except AttributeError as e:
            result_queue.put(("attr", str(e)))
        except Exception as e:
            error_type = type(e).__name__
            error_msg = f"{error_type}: {str(e)}"
            result_queue.put(("error", error_msg))
    
    def execute(self, code: str) -> Tuple[bool, str, Optional[str], Optional[str]]:
        """
        Execute Python code safely in a sandboxed environment.
        
        Args:
            code: Python source code to execute
            
        Returns:
            Tuple of (success: bool, stdout: str, error_type: str, error_message: str)
        """
        if not code or not code.strip():
            return False, "", "EmptyCode", "No code provided for execution."
        
        # Capture stdout
        stdout_capture = io.StringIO()
        
        # Queue for results
        result_queue = queue.Queue()
        
        # Create and start thread
        thread = threading.Thread(
            target=self._execute_code,
            args=(code, stdout_capture, result_queue)
        )
        thread.daemon = True
        thread.start()
        
        # Wait for completion or timeout
        thread.join(timeout=self.timeout_seconds)
        
        if thread.is_alive():
            # Timeout occurred
            return False, stdout_capture.getvalue(), "TimeoutError", f"Execution timed out after {self.timeout_seconds} seconds"
        
        # Get result
        if not result_queue.empty():
            result_type, error_msg = result_queue.get()
            
            if result_type == "success":
                return True, stdout_capture.getvalue(), None, None
            elif result_type == "timeout":
                return False, stdout_capture.getvalue(), "TimeoutError", f"Execution timed out after {self.timeout_seconds} seconds"
            elif result_type == "syntax":
                return False, stdout_capture.getvalue(), "SyntaxError", error_msg
            elif result_type == "name":
                return False, stdout_capture.getvalue(), "NameError", error_msg
            elif result_type == "type":
                return False, stdout_capture.getvalue(), "TypeError", error_msg
            elif result_type == "index":
                return False, stdout_capture.getvalue(), "IndexError", error_msg
            elif result_type == "key":
                return False, stdout_capture.getvalue(), "KeyError", error_msg
            elif result_type == "value":
                return False, stdout_capture.getvalue(), "ValueError", error_msg
            elif result_type == "zerodiv":
                return False, stdout_capture.getvalue(), "ZeroDivisionError", error_msg
            elif result_type == "attr":
                return False, stdout_capture.getvalue(), "AttributeError", error_msg
            else:
                return False, stdout_capture.getvalue(), "RuntimeError", error_msg
        
        return True, stdout_capture.getvalue(), None, None
    
    def execute_with_details(self, code: str) -> Dict:
        """
        Execute code and return detailed results.
        
        Args:
            code: Python source code to execute
            
        Returns:
            Dictionary containing execution results
        """
        success, stdout, error_type, error_msg = self.execute(code)
        
        return {
            "success": success,
            "output": stdout,
            "error_type": error_type,
            "error_message": error_msg,
            "has_output": bool(stdout.strip()),
            "has_error": not success
        }
    
    def get_line_count(self, code: str) -> int:
        """Get the number of lines in the code."""
        return len(code.strip().split('\n'))