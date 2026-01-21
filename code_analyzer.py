"""Code Analysis and Progressive Hints Module"""
import ast
import re
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
import os
from dotenv import load_dotenv

load_dotenv()

class CodeAnalyzer:
    """Analyzes code for errors and generates progressive hints"""
    
    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY not found")
        
        self.llm = ChatGroq(
            api_key=api_key,
            model="llama-3.3-70b-versatile",
            temperature=0.7
        )
        self.parser = StrOutputParser()
    
    def detect_error(self, code: str) -> dict:
        """Detect syntax and logical errors in code"""
        errors = []
        
        # Try to parse Python code
        try:
            ast.parse(code)
        except SyntaxError as e:
            errors.append({
                "type": "SyntaxError",
                "line": e.lineno,
                "message": e.msg,
                "text": e.text
            })
        except Exception as e:
            errors.append({
                "type": type(e).__name__,
                "message": str(e)
            })
        
        # Check for common issues
        common_issues = self._check_common_issues(code)
        errors.extend(common_issues)
        
        return {
            "has_error": len(errors) > 0,
            "errors": errors,
            "code": code
        }
    
    def _check_common_issues(self, code: str) -> list:
        """Check for common programming issues"""
        issues = []
        
        # Check for undefined variables
        if re.search(r'print\s*\(\s*[a-zA-Z_]\w*\s*\)', code):
            if not re.search(r'[a-zA-Z_]\w*\s*=', code):
                issues.append({
                    "type": "PossibleUndefinedVariable",
                    "message": "Variable might not be defined before use"
                })
        
        # Check for indentation issues
        lines = code.split('\n')
        for i, line in enumerate(lines):
            if line and not line[0].isspace() and i > 0:
                if lines[i-1].strip().endswith(':'):
                    issues.append({
                        "type": "IndentationWarning",
                        "line": i + 1,
                        "message": "Expected indentation after ':'"
                    })
        
        # Check for common typos
        if 'fro ' in code or 'fo ' in code:
            issues.append({
                "type": "PossibleTypo",
                "message": "Possible typo: 'fro' or 'fo' - did you mean 'for'?"
            })
        
        if 'wile ' in code:
            issues.append({
                "type": "PossibleTypo",
                "message": "Possible typo: 'wile' - did you mean 'while'?"
            })
        
        return issues
    
    def get_hint_1(self, error_info: dict) -> str:
        """Generate first hint - What's the problem?"""
        code = error_info["code"]
        errors = error_info["errors"]
        
        if not errors:
            return "✅ No syntax errors detected! Your code looks clean."
        
        hint_template = """
        Analyze this code and identify the main problem in ONE sentence:
        
        Code:
        {code}
        
        Error: {error_msg}
        
        Give a VERY SHORT hint (one sentence) that tells what the problem is, without giving the solution.
        Example: "You forgot to define the variable x before using it"
        """
        
        error_msg = errors[0]["message"]
        prompt = ChatPromptTemplate.from_template(hint_template)
        chain = prompt | self.llm | self.parser
        
        hint = chain.invoke({
            "code": code[:500],
            "error_msg": error_msg
        }).strip()
        
        return f"🔍 **Hint 1 - What's wrong:** {hint}"
    
    def get_hint_2(self, error_info: dict) -> str:
        """Generate second hint - Where to look?"""
        code = error_info["code"]
        errors = error_info["errors"]
        
        if not errors:
            return "✅ Code is fine!"
        
        hint_template = """
        Analyze this code with this error:
        
        Code:
        {code}
        
        Error: {error_msg}
        
        Give a SHORT hint (2-3 sentences) about WHERE in the code the problem is and what you should check.
        Example: "Look at line 5 where you're using the variable. Check if it was defined above."
        """
        
        error_msg = errors[0]["message"]
        prompt = ChatPromptTemplate.from_template(hint_template)
        chain = prompt | self.llm | self.parser
        
        hint = chain.invoke({
            "code": code[:500],
            "error_msg": error_msg
        }).strip()
        
        return f"🔎 **Hint 2 - Where to check:** {hint}"
    
    def get_hint_3(self, error_info: dict) -> str:
        """Generate third hint - What to try?"""
        code = error_info["code"]
        errors = error_info["errors"]
        
        if not errors:
            return "✅ Code is fine!"
        
        hint_template = """
        Analyze this code with this error:
        
        Code:
        {code}
        
        Error: {error_msg}
        
        Give a SPECIFIC hint (3-4 sentences) about what kind of fix to try, but not the exact solution.
        Example: "Try changing the order of your statements. Make sure variables are created before you use them."
        """
        
        error_msg = errors[0]["message"]
        prompt = ChatPromptTemplate.from_template(hint_template)
        chain = prompt | self.llm | self.parser
        
        hint = chain.invoke({
            "code": code[:500],
            "error_msg": error_msg
        }).strip()
        
        return f"💡 **Hint 3 - What to try:** {hint}"
    
    def get_full_solution(self, error_info: dict) -> str:
        """Generate the complete fixed code with explanation"""
        code = error_info["code"]
        errors = error_info["errors"]
        
        if not errors:
            return "✅ Your code has no errors!"
        
        solution_template = """
        Fix this code with error and explain the fix:
        
        Code:
        {code}
        
        Error: {error_msg}
        
        Provide:
        1. The CORRECTED code (in a code block)
        2. Brief explanation of what was wrong and how you fixed it
        """
        
        error_msg = errors[0]["message"]
        prompt = ChatPromptTemplate.from_template(solution_template)
        chain = prompt | self.llm | self.parser
        
        solution = chain.invoke({
            "code": code[:500],
            "error_msg": error_msg
        }).strip()
        
        return f"✅ **Full Solution:**\n\n{solution}"


# Test
if __name__ == "__main__":
    analyzer = CodeAnalyzer()
    
    test_code = """
    x = 5
    y = 10
    print(z)  # Error: z not defined
    """
    
    error_info = analyzer.detect_error(test_code)
    print(error_info)
    print("\n" + analyzer.get_hint_1(error_info))
    print("\n" + analyzer.get_hint_2(error_info))
    print("\n" + analyzer.get_hint_3(error_info))
    print("\n" + analyzer.get_full_solution(error_info))
