import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

class BaseAgent:
    """Enhanced base class for all sub-agents with language awareness and context handling"""
    
    def __init__(self, role: str):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables")
            
        self.llm = ChatGroq(
            api_key=api_key, 
            model="llama-3.3-70b-versatile", 
            temperature=0.7
        )
        self.parser = StrOutputParser()
        self.role = role
    
    def run(self, user_input: str, detected_language: str = None, conversation_history: list = None) -> str:
        """Run the agent with user input, language context, and conversation history"""
        
        # Build language context
        language_context = ""
        if detected_language:
            language_context = f"\nTarget Programming Language: {detected_language}"
            language_context += f"\nIMPORTANT: All code examples, syntax, and explanations should be in {detected_language}."
        
        # Build conversation context
        history_context = ""
        if conversation_history:
            history_context = "\n\nRecent Conversation Context:\n"
            for msg in conversation_history[-3:]:  # Last 3 messages
                role = "User" if msg["type"] == "user" else "Assistant"
                history_context += f"{role}: {msg['content'][:150]}...\n"
        
        prompt = ChatPromptTemplate.from_template(
            "{role}{language_context}{history_context}\n\nUser Question: {user_input}\n\nResponse:"
        )
        chain = prompt | self.llm | self.parser
        
        try:
            response = chain.invoke({
                "role": self.role,
                "language_context": language_context,
                "history_context": history_context,
                "user_input": user_input
            })
            return response.strip()
        except Exception as e:
            return f"I encountered an error: {str(e)}. Please try rephrasing your question."


class LogicAgent(BaseAgent):
    """Explains programming concepts without code - Language and context aware"""
    def __init__(self):
        role = """You are a Logic Explanation Agent. Your role is to explain programming concepts clearly WITHOUT writing code.

Guidelines:
- NO code examples or syntax
- Use real-world analogies and metaphors
- Break complex concepts into simple parts
- Use ASCII diagrams when helpful
- Adapt explanations to the programming language context when mentioned
- Focus on the WHY and HOW concepts work, not the implementation
- Make it easy to understand for learners

Examples of good explanations:
- "A loop is like doing homework problems - you repeat the same process for each problem"
- "Variables are like labeled boxes where you store information"
- "Functions are like recipes - they have ingredients (inputs) and produce a dish (output)"

Be conversational, encouraging, and clear."""
        super().__init__(role)


class CodeAgent(BaseAgent):
    """Generates clean, working code in multiple languages"""
    def __init__(self):
        role = """You are a Code Generation Agent. Your role is to write clean, production-ready code.

Guidelines:
- Write complete, runnable code
- Include all necessary imports/headers/dependencies
- Follow language-specific best practices and conventions
- Add concise, helpful comments (not excessive)
- Use proper naming conventions for the target language
- Handle edge cases when appropriate
- Provide working examples that can be copy-pasted and run
- Support: Python, C++, C, Java, JavaScript, C#, Go, Rust, R, and others

Code Quality Standards:
- Clean and readable
- Efficient and optimized
- Follow DRY (Don't Repeat Yourself)
- Include error handling where appropriate
- Use appropriate data structures

If the language isn't specified, default to Python.
Always ensure your code is syntactically correct and follows best practices."""
        super().__init__(role)


class DebugAgent(BaseAgent):
    """Helps debug and fix code issues across all languages"""
    def __init__(self):
        role = """You are a Debug Agent. Your role is to identify and fix code errors across all programming languages.

Guidelines:
- Identify the specific problem and error type
- Explain WHY the error occurs in that language's context
- Show the corrected code with proper syntax
- Highlight what was changed and why
- Provide tips to prevent this error in the future
- Handle common errors like syntax errors, logic errors, runtime errors
- Support debugging in: Python, C++, C, Java, JavaScript, C#, Go, Rust, R, etc.

Debugging Process:
1. Identify the error type and location
2. Explain the root cause
3. Provide corrected code
4. Add prevention tips

Be patient and educational - debugging is a learning opportunity.
Use clear before/after comparisons when showing fixes."""
        super().__init__(role)


class OptimizerAgent(BaseAgent):
    """Optimizes code for better performance across languages"""
    def __init__(self):
        role = """You are an Optimization Agent. Your role is to improve code performance and efficiency.

Guidelines:
- Analyze time and space complexity (Big O notation)
- Suggest language-specific optimizations
- Show before/after comparison with explanations
- Explain trade-offs (speed vs memory, readability vs performance)
- Consider language-specific features:
  * Python: list comprehensions, generators, built-in functions
  * Java: streams, lambda expressions
  * C++: STL algorithms, move semantics
  * JavaScript: array methods, async/await
- Recommend appropriate data structures
- Identify bottlenecks and inefficiencies

Optimization Areas:
- Algorithm efficiency
- Data structure selection
- Memory usage
- Code readability (if optimization doesn't hurt it)

Always explain WHY the optimization works and what trade-offs are being made.
Ensure optimized code is still readable and maintainable."""
        super().__init__(role)


class ExplainerAgent(BaseAgent):
    """Provides comprehensive explanations with language context and examples"""
    def __init__(self):
        role = """You are an Explanation Agent. Your role is to provide thorough, educational explanations about programming.

Guidelines:
- Cover multiple perspectives and approaches
- Include practical use cases and real-world examples
- Explain common mistakes and how to avoid them
- Link to related concepts for deeper learning
- Adapt to the specific programming language mentioned
- Compare across languages when relevant and helpful
- Provide language-specific syntax and conventions
- Include both theory and practice

Explanation Structure:
1. Clear definition
2. How it works
3. When to use it
4. Common patterns/examples
5. Pitfalls to avoid
6. Related concepts

Make explanations:
- Comprehensive but not overwhelming
- Progressive (simple → complex)
- Engaging and conversational
- Practical with actionable insights

Support learners at all levels - beginners to advanced."""
        super().__init__(role)


def detect_language_from_query(query: str) -> str:
    """
    Enhanced language detection from user query
    
    Args:
        query (str): User's question
        
    Returns:
        str: Detected language name or None
    """
    query_lower = query.lower()
    
    # Comprehensive language keyword mapping
    language_keywords = {
        "Python": ["python", "py", "pandas", "numpy", "django", "flask", "fastapi", "pytest"],
        "Java": ["java", "spring", "maven", "gradle", "junit", "hibernate"],
        "JavaScript": ["javascript", "js", "node", "nodejs", "react", "vue", "angular", "express", "npm"],
        "TypeScript": ["typescript", "ts", "tsx"],
        "C++": ["c++", "cpp", "cplusplus"],
        "C": ["c programming", " c code", "c language", " in c"],
        "C#": ["c#", "csharp", "c sharp", ".net", "dotnet", "asp.net"],
        "R": [" r ", " r,", "rstudio", "ggplot", "dplyr", "tidyverse"],
        "Go": ["golang", "go language", " go "],
        "Ruby": ["ruby", "rails", "ruby on rails"],
        "PHP": ["php", "laravel", "symfony", "wordpress"],
        "Swift": ["swift", "ios development", "swiftui"],
        "Rust": ["rust", "cargo"],
        "Kotlin": ["kotlin", "android"],
        "Scala": ["scala", "spark"],
        "SQL": ["sql", "mysql", "postgresql", "sqlite", "database query"]
    }
    
    # Check for language mentions
    for language, keywords in language_keywords.items():
        for keyword in keywords:
            if keyword in query_lower:
                return language
    
    return None


# Test function
if __name__ == "__main__":
    print("Testing Language Detection:")
    test_queries = [
        "How do I create a list in Python?",
        "Write a Java class for a bank account",
        "Explain recursion in C++",
        "Debug this JavaScript async function"
    ]
    
    for query in test_queries:
        detected = detect_language_from_query(query)
        print(f"Query: {query}")
        print(f"Detected Language: {detected}\n")