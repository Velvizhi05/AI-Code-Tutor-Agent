import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

class SupervisorAgent:
    """Enhanced Supervisor Agent - Routes queries with language awareness and context understanding"""
    
    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables")
        
        self.llm = ChatGroq(
            api_key=api_key,
            model="llama-3.3-70b-versatile",
            temperature=0.5
        )
        self.parser = StrOutputParser()
    
    def determine_best_agent(self, user_input: str, conversation_history: list = None) -> tuple:
        """Use Groq LLM to determine best agent and detect language with enhanced context"""
        
        # Build context from conversation history
        context = ""
        if conversation_history:
            context = "Previous conversation:\n"
            for msg in conversation_history[-5:]:  # Last 5 messages for context
                role = "User" if msg["type"] == "user" else "Assistant"
                context += f"{role}: {msg['content'][:200]}\n"
            context += "\n"
        
        routing_template = """You are an intelligent supervisor analyzing coding-related questions.

Available specialized agents:
- LogicAgent: For explaining programming concepts, theory, and logic WITHOUT code examples
- CodeAgent: For writing, generating, or creating code in any programming language
- DebugAgent: For fixing errors, troubleshooting, and debugging code issues
- OptimizerAgent: For improving code performance, efficiency, and optimization
- ExplainerAgent: For detailed explanations, tutorials, and comprehensive answers

{context}Current User Question: {user_input}

Analyze the question and return TWO things on separate lines:
Line 1: The most appropriate agent name (LogicAgent, CodeAgent, DebugAgent, OptimizerAgent, or ExplainerAgent)
Line 2: Programming language if mentioned (Python, Java, JavaScript, C++, C, C#, Go, Rust, R, etc.) or "None"

Guidelines:
- If asking "how to" or "write a" → CodeAgent
- If mentioning "error", "bug", "not working" → DebugAgent
- If asking "explain" or "what is" → ExplainerAgent or LogicAgent
- If asking "optimize" or "improve" → OptimizerAgent
- If no language specified, write "None" on line 2

Example output:
CodeAgent
Python"""
        
        routing_prompt = ChatPromptTemplate.from_template(routing_template)
        chain = routing_prompt | self.llm | self.parser
        
        try:
            response = chain.invoke({
                "user_input": user_input,
                "context": context
            }).strip()
            
            # Parse response
            lines = response.split('\n')
            agent_name = lines[0].strip()
            detected_language = lines[1].strip() if len(lines) > 1 else "None"
            
            # Validate agent name
            valid_agents = ["LogicAgent", "CodeAgent", "DebugAgent", "OptimizerAgent", "ExplainerAgent"]
            
            for agent in valid_agents:
                if agent.lower() in agent_name.lower():
                    agent_name = agent
                    break
            else:
                # Default to ExplainerAgent if no match
                agent_name = "ExplainerAgent"
            
            # Clean up language
            if detected_language.lower() in ["none", "not mentioned", "n/a", "not specified"]:
                detected_language = None
            
            return agent_name, detected_language
            
        except Exception as e:
            print(f"Error in determine_best_agent: {e}")
            return "ExplainerAgent", None
    
    def call_single_agent(self, user_input: str, agent_name: str, 
                         detected_language: str = None, 
                         conversation_history: list = None) -> dict:
        """Call specific agent with language context and conversation history"""
        
        from sub_agents import (
            LogicAgent, CodeAgent, DebugAgent, 
            OptimizerAgent, ExplainerAgent
        )
        
        results = {}
        
        try:
            if agent_name == "LogicAgent":
                result = LogicAgent().run(user_input, detected_language, conversation_history)
                results["logic_output"] = result
            
            elif agent_name == "CodeAgent":
                result = CodeAgent().run(user_input, detected_language, conversation_history)
                results["code_output"] = result
            
            elif agent_name == "DebugAgent":
                result = DebugAgent().run(user_input, detected_language, conversation_history)
                results["debug_output"] = result
            
            elif agent_name == "OptimizerAgent":
                result = OptimizerAgent().run(user_input, detected_language, conversation_history)
                results["optimizer_output"] = result
            
            else:  # ExplainerAgent
                result = ExplainerAgent().run(user_input, detected_language, conversation_history)
                results["explainer_output"] = result
            
            results["agent_used"] = agent_name
            results["language_detected"] = detected_language
            
        except Exception as e:
            results["error"] = f"Error calling {agent_name}: {str(e)}"
            results["agent_used"] = agent_name
            results["fallback_message"] = "I encountered an issue. Could you rephrase your question?"
        
        return results


# Global supervisor instance
supervisor = SupervisorAgent()


def route_query(user_query: str, conversation_history: list = None) -> dict:
    """
    Enhanced routing flow with multi-language support:
    1. Supervisor analyzes query with Groq LLM + conversation history
    2. Determines best agent AND detects programming language
    3. Calls agent with language context and history
    4. Returns answer with metadata
    
    Args:
        user_query (str): The user's question
        conversation_history (list): Previous conversation for context
        
    Returns:
        dict: Contains agent output, agent used, and language detected
    """
    
    if not user_query or not user_query.strip():
        return {
            "error": "Empty query received",
            "agent_used": "None"
        }
    
    # Step 1: Determine best agent and detect language
    best_agent, detected_language = supervisor.determine_best_agent(
        user_query, 
        conversation_history
    )
    
    # Step 2: Call agent with language context and conversation history
    result = supervisor.call_single_agent(
        user_query, 
        best_agent, 
        detected_language,
        conversation_history
    )
    
    return result


# For backward compatibility and testing
if __name__ == "__main__":
    # Test cases
    test_queries = [
        "Write a Python function to calculate fibonacci numbers",
        "Explain what recursion is",
        "My Java code has a NullPointerException",
        "How can I optimize this sorting algorithm?",
        "What is object-oriented programming?"
    ]
    
    print("Testing Supervisor Agent Routing:\n")
    for query in test_queries:
        print(f"Query: {query}")
        result = route_query(query)
        print(f"Routed to: {result.get('agent_used')}")
        print(f"Language: {result.get('language_detected', 'Not specified')}")
        print("-" * 50)