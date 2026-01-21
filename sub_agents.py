import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

class BaseAgent:
    """Base class for all sub-agents using LangChain"""
    
    def __init__(self, role: str):
        api_key = os.getenv("GROQ_API_KEY")
        self.llm = ChatGroq(api_key=api_key, model="llama-3.3-70b-versatile", temperature=0.7)
        self.parser = StrOutputParser()
        self.role = role
    
    def run(self, user_input: str) -> str:
        """Run the agent with user input"""
        prompt = ChatPromptTemplate.from_template("{role}\n\nUser Question: {user_input}")
        chain = prompt | self.llm | self.parser
        return chain.invoke({"role": self.role, "user_input": user_input})


class LogicAgent(BaseAgent):
    """Explains concepts without code"""
    def __init__(self):
        role = """You are a Logic Explanation Agent. Explain programming concepts clearly.
- NO code examples
- Use real-world analogies
- Break into simple parts
- ASCII diagrams if helpful"""
        super().__init__(role)


class CodeAgent(BaseAgent):
    """Generates working Python code"""
    def __init__(self):
        role = """You are a Code Generation Agent. Write clean, working Python code.
- Complete, runnable code
- Include imports
- Keep comments minimal
- Ensure it works"""
        super().__init__(role)


class DebugAgent(BaseAgent):
    """Helps debug and fix code issues"""
    def __init__(self):
        role = """You are a Debug Agent. Help fix code errors.
- Identify the problem
- Explain why it happens
- Show corrected code
- Provide prevention tips"""
        super().__init__(role)


class OptimizerAgent(BaseAgent):
    """Optimizes code for performance"""
    def __init__(self):
        role = """You are an Optimization Agent. Improve code performance.
- Analyze complexity
- Suggest improvements
- Show before/after
- Explain trade-offs"""
        super().__init__(role)


class ExplainerAgent(BaseAgent):
    """Provides detailed explanations"""
    def __init__(self):
        role = """You are an Explanation Agent. Provide comprehensive explanations.
- Cover different perspectives
- Include use cases
- Explain common mistakes
- Link to related concepts"""
        super().__init__(role)

