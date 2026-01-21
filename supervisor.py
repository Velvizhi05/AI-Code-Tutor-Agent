import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

class SupervisorAgent:
    """Supervisor Agent - Uses Groq LLM to decide which ONE agent to call"""
    
    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY not found")
        
        self.llm = ChatGroq(
            api_key=api_key,
            model="llama-3.3-70b-versatile",
            temperature=0.5
        )
        self.parser = StrOutputParser()
    
    def determine_best_agent(self, user_input: str, conversation_history: list = None) -> str:
        """Use Groq LLM to determine which ONE best agent to call"""
        
        # Build context from conversation history
        context = ""
        if conversation_history:
            context = "Previous conversation:\n"
            for msg in conversation_history[-5:]:  # Last 5 messages for context
                role = "User" if msg["type"] == "user" else "Assistant"
                context += f"{role}: {msg['content'][:200]}\n"
            context += "\n"
        
        routing_template = """You are a supervisor. Analyze the conversation and decide which ONE agent is best:

Available agents:
- LogicAgent: For explaining concepts without code
- CodeAgent: For writing Python code
- DebugAgent: For fixing errors
- OptimizerAgent: For performance improvement
- ExplainerAgent: For detailed explanations

{context}Current User Question: {user_input}

Return ONLY the agent name. Example: CodeAgent"""
        
        routing_prompt = ChatPromptTemplate.from_template(routing_template)
        chain = routing_prompt | self.llm | self.parser
        response = chain.invoke({"user_input": user_input, "context": context}).strip()
        
        # Ensure valid agent name
        valid_agents = ["LogicAgent", "CodeAgent", "DebugAgent", "OptimizerAgent", "ExplainerAgent"]
        
        for agent in valid_agents:
            if agent in response:
                return agent
        
        return "ExplainerAgent"  # Default
    
    def call_single_agent(self, user_input: str, agent_name: str, conversation_history: list = None) -> dict:
        """Call only ONE agent with conversation awareness"""
        
        from sub_agents import LogicAgent, CodeAgent, DebugAgent, OptimizerAgent, ExplainerAgent
        
        results = {}
        
        try:
            if agent_name == "LogicAgent":
                result = LogicAgent().run(user_input)
                results["logic_output"] = result
            
            elif agent_name == "CodeAgent":
                result = CodeAgent().run(user_input)
                results["code_output"] = result
            
            elif agent_name == "DebugAgent":
                result = DebugAgent().run(user_input)
                results["debug_output"] = result
            
            elif agent_name == "OptimizerAgent":
                result = OptimizerAgent().run(user_input)
                results["optimizer_output"] = result
            
            else:  # ExplainerAgent
                result = ExplainerAgent().run(user_input)
                results["explainer_output"] = result
            
            # Add which agent was used
            results["agent_used"] = agent_name
            
        except Exception as e:
            results["error"] = f"Error calling {agent_name}: {str(e)}"
            results["agent_used"] = agent_name
        
        return results


supervisor = SupervisorAgent()


def route_query(user_query: str, conversation_history: list = None) -> dict:
    """
    Main flow with conversation context:
    1. Supervisor analyzes with Groq LLM + conversation history
    2. Groq decides which ONE agent to call
    3. Call that ONE agent with conversation awareness
    4. Return answer
    """
    
    # Step 1: Use Groq LLM to determine best agent (with conversation context)
    best_agent = supervisor.determine_best_agent(user_query, conversation_history)
    
    # Step 2: Call ONLY that one agent (with conversation history)
    result = supervisor.call_single_agent(user_query, best_agent, conversation_history)
    
    # Step 3: Return result
    return result
