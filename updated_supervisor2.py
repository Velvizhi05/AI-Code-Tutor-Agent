import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from sub_agents import (
    LogicAgent,
    CodeAgent,
    DebugAgent,
    OptimizerAgent,
    ExplainerAgent
)

load_dotenv()


class Supervisor:
    def __init__(self):
        self.logic_agent = LogicAgent()
        self.code_agent = CodeAgent()
        self.debug_agent = DebugAgent()
        self.optimizer_agent = OptimizerAgent()
        self.explainer_agent = ExplainerAgent()

        api_key = os.getenv("GROQ_API_KEY")
        self.llm = ChatGroq(
            api_key=api_key,
            model="llama-3.3-70b-versatile",
            temperature=0
        )
        self.parser = StrOutputParser()

        self.router_prompt = ChatPromptTemplate.from_template("""
You are an AI router like ChatGPT.

Decide which agent is BEST.

Rules:
- Coding request → CodeAgent
- Bug / error / not working → DebugAgent
- Improve / optimize → OptimizerAgent
- How / why / explain → ExplainerAgent
- Algorithm / logic → LogicAgent

Return ONLY agent name.

User Question:
{user_input}
""")

    def determine_agent(self, user_input):
        chain = self.router_prompt | self.llm | self.parser
        agent = chain.invoke({"user_input": user_input}).strip()

        if agent not in [
            "LogicAgent", "CodeAgent",
            "DebugAgent", "OptimizerAgent",
            "ExplainerAgent"
        ]:
            agent = "ExplainerAgent"

        return agent

    def route_query(self, user_input, chat_history="", code_snippet=""):
        agent = self.determine_agent(user_input)

        if agent == "CodeAgent":
            reply = self.code_agent.run(user_input, chat_history, code_snippet)
        elif agent == "DebugAgent":
            reply = self.debug_agent.run(user_input, chat_history, code_snippet)
        elif agent == "OptimizerAgent":
            reply = self.optimizer_agent.run(user_input, chat_history, code_snippet)
        elif agent == "LogicAgent":
            reply = self.logic_agent.run(user_input, chat_history, code_snippet)
        else:
            reply = self.explainer_agent.run(user_input, chat_history, code_snippet)

        return {"agent": agent, "reply": reply}


supervisor = Supervisor()

def route_query(user_input, chat_history="", code_snippet=""):
    return supervisor.route_query(user_input, chat_history, code_snippet)
