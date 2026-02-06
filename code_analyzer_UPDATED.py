"""Enhanced Multi-Language Code Analysis and Progressive Hints Module"""
import ast
import re
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
import os
from dotenv import load_dotenv

load_dotenv()

class CodeAnalyzer:
    """Enhanced analyzer for code errors across multiple programming languages with AI-powered insights"""
    
    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables")
        
        self.llm = ChatGroq(
            api_key=api_key,
            model="llama-3.3-70b-versatile",
            temperature=0.7
        )
        self.parser = StrOutputParser()
        
        # Enhanced language-specific configurations
        self.language_configs = {
            "Python": {
                "file_extension": ".py",
                "comment_syntax": "#",
                "common_errors": ["IndentationError", "SyntaxError", "NameError", "TypeError", "ValueError"],
                "supports_ast": True
            },
            "C++": {
                "file_extension": ".cpp",
                "comment_syntax": "//",
                "common_errors": ["Syntax Error", "Segmentation Fault", "Undefined Reference", "Memory Leak"],
                "supports_ast": False
            },
            "C": {
                "file_extension": ".c",
                "comment_syntax": "//",
                "common_errors": ["Syntax Error", "Segmentation Fault", "Undefined Reference", "Memory Error"],
                "supports_ast": False
            },
            "Java": {
                "file_extension": ".java",
                "comment_syntax": "//",
                "common_errors": ["Syntax Error", "NullPointerException", "ClassNotFoundException", "ArrayIndexOutOfBoundsException"],
                "supports_ast": False
            },
            "JavaScript": {
                "file_extension": ".js",
                "comment_syntax": "//",
                "common_errors": ["SyntaxError", "ReferenceError", "TypeError", "RangeError"],
                "supports_ast": False
            },
            "C#": {
                "file_extension": ".cs",
                "comment_syntax": "//",
                "common_errors": ["Syntax Error", "NullReferenceException", "IndexOutOfRangeException"],
                "supports_ast": False
            },
            "R": {
                "file_extension": ".r",
                "comment_syntax": "#",
                "common_errors": ["Syntax Error", "Object Not Found", "Unexpected Symbol", "Subscript Out of Bounds"],
                "supports_ast": False
            },
            "Go": {
                "file_extension": ".go",
                "comment_syntax": "//",
                "common_errors": ["Syntax Error", "Undefined", "Type Mismatch", "Index Out of Range"],
                "supports_ast": False
            },
            "Ruby": {
                "file_extension": ".rb",
                "comment_syntax": "#",
                "common_errors": ["SyntaxError", "NameError", "NoMethodError", "ArgumentError"],
                "supports_ast": False
            },
            "PHP": {
                "file_extension": ".php",
                "comment_syntax": "//",
                "common_errors": ["Parse Error", "Fatal Error", "Undefined Variable", "Call to Undefined Function"],
                "supports_ast": False
            },
            "Swift": {
                "file_extension": ".swift",
                "comment_syntax": "//",
                "common_errors": ["Syntax Error", "Type Mismatch", "Unexpectedly Found Nil", "Index Out of Range"],
                "supports_ast": False
            },
            "Rust": {
                "file_extension": ".rs",
                "comment_syntax": "//",
                "common_errors": ["Syntax Error", "Type Mismatch", "Borrow Checker Error", "Lifetime Error"],
                "supports_ast": False
            }
        }
    
    def detect_error(self, code: str, language: str = "Python") -> dict:
        """
        Detect syntax and logical errors in code for specified language
        
        Args:
            code (str): Source code to analyze
            language (str): Programming language
            
        Returns:
            dict: Error information including type, location, and details
        """
        errors = []
        
        # Get language config
        lang_config = self.language_configs.get(language, self.language_configs["Python"])
        
        # For Python, try AST parsing first
        if language == "Python" and lang_config.get("supports_ast"):
            try:
                ast.parse(code)
            except SyntaxError as e:
                errors.append({
                    "type": "SyntaxError",
                    "line": e.lineno,
                    "message": e.msg,
                    "text": e.text.strip() if e.text else "",
                    "severity": "high"
                })
            except IndentationError as e:
                errors.append({
                    "type": "IndentationError",
                    "line": e.lineno,
                    "message": "Incorrect indentation",
                    "text": e.text.strip() if e.text else "",
                    "severity": "high"
                })
            except Exception as e:
                errors.append({
                    "type": type(e).__name__,
                    "message": str(e),
                    "severity": "medium"
                })
        else:
            # Use LLM for other languages
            llm_errors = self._detect_error_with_llm(code, language)
            errors.extend(llm_errors)
        
        # Check for language-specific common issues
        common_issues = self._check_language_specific_issues(code, language)
        errors.extend(common_issues)
        
        return {
            "has_error": len(errors) > 0,
            "errors": errors,
            "code": code,
            "language": language,
            "error_count": len(errors)
        }
    
    def _detect_error_with_llm(self, code: str, language: str) -> list:
        """Use LLM to detect errors in non-Python languages or complex issues"""
        
        detection_template = """You are an expert code analyzer for {language}.

Analyze this code and identify ANY syntax errors, logical errors, or potential issues:

```{language_lower}
{code}
```

Return errors in this EXACT format (one per line):
ERROR_TYPE: <type> | LINE: <number> | MESSAGE: <description> | SEVERITY: <high/medium/low>

If NO errors found, return exactly: "NO_ERRORS"

Be thorough but concise. Focus on actual errors, not style suggestions."""
        
        prompt = ChatPromptTemplate.from_template(detection_template)
        chain = prompt | self.llm | self.parser
        
        try:
            response = chain.invoke({
                "code": code[:1000],  # Limit code length for API
                "language": language,
                "language_lower": language.lower()
            }).strip()
            
            if "NO_ERRORS" in response.upper():
                return []
            
            # Parse LLM response
            errors = []
            lines = response.split('\n')
            
            for line in lines:
                if "ERROR_TYPE:" in line:
                    try:
                        parts = line.split('|')
                        error = {
                            "type": parts[0].split(':')[1].strip() if len(parts) > 0 else "Unknown Error",
                            "line": int(re.search(r'\d+', parts[1]).group()) if len(parts) > 1 and re.search(r'\d+', parts[1]) else None,
                            "message": parts[2].split(':')[1].strip() if len(parts) > 2 else "Error detected",
                            "severity": parts[3].split(':')[1].strip() if len(parts) > 3 else "medium"
                        }
                        errors.append(error)
                    except Exception as parse_error:
                        # If parsing fails, create generic error
                        continue
            
            # If parsing failed completely but response exists, create generic error
            if not errors and response and "NO_ERRORS" not in response.upper():
                errors.append({
                    "type": f"{language} Analysis",
                    "message": response[:200],
                    "severity": "medium"
                })
            
            return errors
            
        except Exception as e:
            return [{
                "type": "Analysis Error",
                "message": f"Could not analyze {language} code: {str(e)}",
                "severity": "low"
            }]
    
    def _check_language_specific_issues(self, code: str, language: str) -> list:
        """Check for common issues specific to each language"""
        issues = []
        
        if language == "Python":
            # Check for undefined variables in print statements
            print_matches = re.findall(r'print\s*\(\s*([a-zA-Z_]\w*)\s*\)', code)
            if print_matches:
                # Check if variables are defined
                for var in print_matches:
                    if not re.search(rf'\b{var}\s*=', code):
                        issues.append({
                            "type": "PossibleUndefinedVariable",
                            "message": f"Variable '{var}' might not be defined before use",
                            "severity": "medium"
                        })
                        break  # Only report once
        
        elif language in ["C++", "C"]:
            # Check for missing semicolons
            lines = code.split('\n')
            for i, line in enumerate(lines):
                stripped = line.strip()
                if stripped and not stripped.endswith((';', '{', '}', ':', '/', '*')):
                    # Skip preprocessor directives and comments
                    if not stripped.startswith(('#', '//', '/*', '*')):
                        # Check if it looks like a statement
                        if any(keyword in stripped for keyword in ['int', 'char', 'float', 'return', 'printf', 'cout']):
                            issues.append({
                                "type": "PossibleMissingSemicolon",
                                "line": i + 1,
                                "message": "Statement might be missing a semicolon",
                                "severity": "high"
                            })
                            break  # Only report first instance
        
        elif language == "Java":
            # Check for class declaration
            if "class" not in code.lower() and "interface" not in code.lower():
                issues.append({
                    "type": "MissingClassDeclaration",
                    "message": "Java programs require a class or interface declaration",
                    "severity": "high"
                })
            
            # Check for main method if it looks like a complete program
            if "public" in code and "class" in code and "main" not in code:
                issues.append({
                    "type": "PossibleMissingMainMethod",
                    "message": "Java application might be missing a main method",
                    "severity": "medium"
                })
        
        elif language == "JavaScript":
            # Check for unmatched parentheses
            if code.count('(') != code.count(')'):
                issues.append({
                    "type": "UnmatchedParentheses",
                    "message": "Mismatched parentheses detected",
                    "severity": "high"
                })
            
            # Check for unmatched braces
            if code.count('{') != code.count('}'):
                issues.append({
                    "type": "UnmatchedBraces",
                    "message": "Mismatched curly braces detected",
                    "severity": "high"
                })
        
        elif language == "C#":
            # Check for namespace
            if "namespace" not in code.lower() and len(code.split('\n')) > 5:
                issues.append({
                    "type": "PossibleMissingNamespace",
                    "message": "C# programs typically use a namespace declaration",
                    "severity": "low"
                })
        
        return issues
    
    def get_hint_1(self, error_info: dict, language: str = "Python") -> str:
        """Generate first hint - What's the problem?"""
        code = error_info["code"]
        errors = error_info["errors"]
        
        if not errors:
            return f"✅ No syntax errors detected in your {language} code! Great job!"
        
        hint_template = """You are a helpful coding tutor. A student wrote this {language} code with an error.

Code:
```{language_lower}
{code}
```

Error: {error_msg}

Give a VERY SHORT hint (ONE sentence, max 15 words) that tells WHAT the problem is, without giving away the solution.

Examples:
- "You're trying to use a variable that doesn't exist yet"
- "Missing a required symbol at the end of the statement"
- "The indentation isn't consistent"

Be encouraging and educational!"""
        
        error_msg = errors[0].get("message", "Unknown error")
        error_type = errors[0].get("type", "Error")
        
        prompt = ChatPromptTemplate.from_template(hint_template)
        chain = prompt | self.llm | self.parser
        
        try:
            hint = chain.invoke({
                "language": language,
                "language_lower": language.lower(),
                "code": code[:500],
                "error_msg": f"{error_type}: {error_msg}"
            }).strip()
            
            return f"💡 **Hint 1 - What's wrong:** {hint}"
        except Exception as e:
            return f"💡 **Hint 1:** There seems to be a {error_type} in your {language} code."
    
    def get_hint_2(self, error_info: dict, language: str = "Python") -> str:
        """Generate second hint - Where to look?"""
        code = error_info["code"]
        errors = error_info["errors"]
        
        if not errors:
            return f"✅ Your {language} code looks good!"
        
        hint_template = """You are a helpful coding tutor. Guide a student to find the error location.

Code:
```{language_lower}
{code}
```

Error: {error_msg}{line_info}

Give a SHORT hint (2-3 sentences max) about WHERE in the code to look and WHAT to check for.
Be specific about line numbers if known. Don't give the solution, just guide them to the right place.

Example: "Check line 5 where you're printing the result. Look at what variable you're using and check if it was created earlier in your code."

Be supportive and helpful!"""
        
        error_msg = errors[0].get("message", "Unknown error")
        error_type = errors[0].get("type", "Error")
        line_info = f" (Line {errors[0]['line']})" if errors[0].get('line') else ""
        
        prompt = ChatPromptTemplate.from_template(hint_template)
        chain = prompt | self.llm | self.parser
        
        try:
            hint = chain.invoke({
                "language": language,
                "language_lower": language.lower(),
                "code": code[:500],
                "error_msg": f"{error_type}: {error_msg}",
                "line_info": line_info
            }).strip()
            
            return f"🔍 **Hint 2 - Where to check:** {hint}"
        except Exception as e:
            line_str = f" near line {errors[0]['line']}" if errors[0].get('line') else ""
            return f"🔍 **Hint 2:** Look{line_str} for the {error_type}."
    
    def get_full_solution(self, error_info: dict, language: str = "Python") -> str:
        """Generate the complete fixed code with explanation"""
        code = error_info["code"]
        errors = error_info["errors"]
        
        if not errors:
            return f"✅ Your {language} code has no errors! Well done!"
        
        solution_template = """You are an expert coding tutor. Help fix this {language} code.

Buggy Code:
```{language_lower}
{code}
```

Error: {error_msg}

Provide:
1. **Corrected Code** - The fixed {language} code in a code block
2. **What Was Wrong** - Brief explanation (2-3 sentences)
3. **How to Avoid This** - One practical tip for the future

Keep it concise and educational. Format the corrected code properly with syntax highlighting."""
        
        error_msg = errors[0].get("message", "Unknown error")
        error_type = errors[0].get("type", "Error")
        
        prompt = ChatPromptTemplate.from_template(solution_template)
        chain = prompt | self.llm | self.parser
        
        try:
            solution = chain.invoke({
                "language": language,
                "language_lower": language.lower(),
                "code": code[:700],
                "error_msg": f"{error_type}: {error_msg}"
            }).strip()
            
            return f"✅ **Full Solution:**\n\n{solution}"
        except Exception as e:
            return f"✅ **Solution:** The error is a {error_type}. Review the error message and fix the issue in your code."


# Test and demonstration
if __name__ == "__main__":
    analyzer = CodeAnalyzer()
    
    print("="*60)
    print("ENHANCED CODE ANALYZER - MULTI-LANGUAGE TESTING")
    print("="*60)
    
    # Test Python
    python_code = """
x = 5
y = 10
print(z)
    """
    
    print("\n📝 Python Test")
    print("-" * 40)
    error_info = analyzer.detect_error(python_code, "Python")
    print(f"Errors Found: {error_info['error_count']}")
    if error_info["has_error"]:
        print("\n" + analyzer.get_hint_1(error_info, "Python"))
        print("\n" + analyzer.get_hint_2(error_info, "Python"))
        print("\n" + analyzer.get_full_solution(error_info, "Python"))
    
    # Test Java
    java_code = """
public static void main(String[] args) {
    int x = 5
    System.out.println(x);
}
    """
    
    print("\n\n📝 Java Test")
    print("-" * 40)
    error_info = analyzer.detect_error(java_code, "Java")
    print(f"Errors Found: {error_info['error_count']}")
    if error_info["has_error"]:
        print("\n" + analyzer.get_hint_1(error_info, "Java"))
        print("\n" + analyzer.get_hint_2(error_info, "Java"))
    
    # Test C++
    cpp_code = """
#include <iostream>
int main() {
    int x = 10
    std::cout << x << std::endl;
    return 0;
}
    """
    
    print("\n\n📝 C++ Test")
    print("-" * 40)
    error_info = analyzer.detect_error(cpp_code, "C++")
    print(f"Errors Found: {error_info['error_count']}")
    if error_info["has_error"]:
        print("\n" + analyzer.get_hint_1(error_info, "C++"))
    
    print("\n" + "="*60)
    print("Testing Complete!")
    print("="*60)