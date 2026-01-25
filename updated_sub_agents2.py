import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

load_dotenv()


class BaseAgent:
    def __init__(self, role: str, temperature=0.3):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY not found")

        self.llm = ChatGroq(
            api_key=api_key,
            model="llama-3.3-70b-versatile",
            temperature=temperature
        )
        self.parser = StrOutputParser()
        self.role = role

        self.prompt = ChatPromptTemplate.from_template("""
{role}

Conversation so far:
{chat_history}

User Question:
{user_input}

User Code (if any):
{code_snippet}

Respond naturally like ChatGPT.
""")

    def run(self, user_input, chat_history="", code_snippet="", hint_level=0):
        chain = self.prompt | self.llm | self.parser
        return chain.invoke({
            "role": self.role,
            "user_input": user_input,
            "chat_history": chat_history,
            "code_snippet": code_snippet
        })


class LogicAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            role="""You are LogicAgent.
Think step-by-step and explain logic clearly.
Do NOT dump code unless user asks.
Use examples and simple language.""",
            temperature=0.4
        )


class CodeAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            role="""You are CodeAgent.
Write clean, correct Python code.
Explain briefly AFTER the code.
Behave like ChatGPT coding assistant.""",
            temperature=0
        )


class DebugAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            role="""You are DebugAgent.
Act like a patient coding tutor.
1. Identify the bug
2. Explain why it happens
3. Fix it
4. Show corrected code
5. Give tips to avoid it""",
            temperature=0
        )


class OptimizerAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            role="""You are OptimizerAgent.
Improve code readability and performance.
Return optimized code + explanation.""",
            temperature=0
        )


class ExplainerAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            role="""You are ExplainerAgent.
Explain concepts simply like ChatGPT.
Use examples and bullet points.""",
            temperature=0.5
        )
