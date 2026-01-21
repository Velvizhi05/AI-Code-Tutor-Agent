# 🤖 AI Code Tutor - Complete System Documentation

## 📋 Project Structure

```
ai_code_tutor/
├── supervisor.py         # Sequential agent coordinator
├── sub_agents.py         # Legacy agents (optional)
├── app.py               # Streamlit web interface
├── requirements.txt     # Python dependencies
├── .env                 # API key configuration
└── __pycache__/         # Python cache directory
```

---

## 🎯 System Overview

The AI Code Tutor implements a **7-stage sequential agent workflow** following Google's ADK (Agent Development Kit) pattern. Each stage processes the user's question through a specialized agent role.

### 7-Stage Sequential Workflow:

1. **🎯 User Level Detector** - Assesses programmer skill level (Beginner/Intermediate/Advanced)
2. **📋 Problem Analyst** - Clarifies the problem without solving it
3. **💡 Concept Explainer** - Teaches the core concept needed
4. **📝 Step Decomposer** - Breaks the solution into logical steps
5. **🎯 Hint Generator** - Provides 3 progressive hints (gentle → strong)
6. **💻 Code Assistant** - Provides minimal, runnable code example
7. **🐛 Debug Coach** - Teaches debugging and error prevention

---

## 📁 File Details

### 1. supervisor.py
**Purpose:** Main coordinator for the 7-stage sequential workflow

**Key Classes:**
- `SequentialTutorAgent`: Main orchestrator that calls each agent in sequence

**Key Methods:**
- `call_agent()`: Calls a single agent with its instruction and user input
- `run_sequential_workflow()`: Executes all 7 stages and returns a dictionary with results

**Returns:** Dictionary with keys:
- `user_level`
- `problem_understanding`
- `concept_explanation`
- `step_decomposition`
- `hints`
- `code_example`
- `debug_guidance`

### 2. app.py
**Purpose:** Streamlit web interface for the tutor system

**Features:**
- 7 organized tabs for each workflow stage
- Sidebar with system information
- Code execution sandbox
- Workflow history management
- Clear history button
- Error handling and user feedback

**Components:**
- Input area for coding questions
- Run Workflow button
- Results display with tabs
- Code execution section

### 3. requirements.txt
**Python Dependencies:**
```
groq                    # Groq LLM API client
python-dotenv          # Environment variable management
streamlit>=1.28.0      # Web UI framework
```

### 4. .env
**Configuration:**
- `GROQ_API_KEY`: Your Groq API key for authentication

### 5. sub_agents.py (Legacy - Optional)
Contains individual specialized agents if needed for alternative routing mode.

---

## 🚀 How to Run

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Environment Variable
```bash
$env:GROQ_API_KEY = 'your_api_key_here'
```

### 3. Run the Application
```bash
streamlit run app.py --server.port=8502
```

### 4. Access in Browser
```
http://localhost:8502
```

---

## 💻 Usage Example

### Input:
```
"How do I sort a list in Python?"
```

### Workflow Output:

**Stage 1 - User Level:**
```
Level: BEGINNER
Reason: Question indicates basic Python knowledge
```

**Stage 2 - Problem Analysis:**
```
Problem Statement: User wants to understand how to arrange list items in order
Blocking Point: Unfamiliar with Python sorting methods
Key Concepts: Lists, sorting algorithms, Python built-ins
```

**Stage 3 - Concept Explanation:**
```
Concept: Sorting
Explanation: Sorting arranges items in a specific order (ascending/descending). 
Python provides built-in sort methods like sort() and sorted().
Why It Matters: Essential for organizing data efficiently
```

**Stage 4 - Step Decomposition:**
```
1. Create or get your list
2. Choose a sorting method (sort() or sorted())
3. Specify the order (ascending/descending) if needed
4. Apply the method to your list
```

**Stage 5 - Progressive Hints:**
```
Hint 1: Think about Python's built-in methods for lists
Hint 2: Look for methods that start with 's'
Hint 3: Use either list.sort() for in-place sorting or sorted() function
```

**Stage 6 - Code Example:**
```python
# Create a list
numbers = [3, 1, 4, 1, 5, 9, 2, 6]

# Method 1: sort() modifies the list
numbers.sort()  # Ascending order

# Method 2: sorted() returns new list
sorted_nums = sorted(numbers, reverse=True)  # Descending

# Result: [1, 1, 2, 3, 4, 5, 6, 9]
```

**Stage 7 - Debug Guidance:**
```
Common Errors: Using sort() on non-sortable items, not handling None values
How to Debug: Check list data types, use try-except, print intermediate values
Prevention Tip: Always ensure list items are comparable before sorting
```

---

## 🔧 Technical Implementation

### Groq API Integration
```python
self.client = Groq(api_key=api_key)
response = self.client.chat.completions.create(
    model="llama-3.3-70b-versatile",
    messages=messages,
    temperature=0.7,
    max_tokens=1024
)
```

### Streamlit Features
- **Session State:** Maintains workflow history
- **Tabs:** Organize results by stage
- **Expanders:** Collapsible result sections
- **Spinner:** Progress indication
- **Code Highlighting:** Syntax-highlighted code blocks
- **Code Execution:** Sandbox for testing code

### Data Flow
```
User Input
    ↓
supervisor.route_query()
    ↓
[7 Sequential Agents]
    ↓
Results Dictionary
    ↓
Streamlit Tabs Display
```

---

## 🎓 Learning Approach

This system follows educational principles:

1. **Level Assessment** - Customize teaching to skill level
2. **Problem Clarification** - Ensure understanding before teaching
3. **Concept First** - Teach core concept before solution
4. **Guided Steps** - Break into manageable pieces
5. **Progressive Hints** - Hints become more specific
6. **Code Example** - Minimal, runnable implementation
7. **Debugging Skills** - Teach how to debug, not just the fix

---

## 📊 Configuration

### Model Settings
- **Model:** llama-3.3-70b-versatile
- **Temperature:** 0.7 (creative but focused)
- **Max Tokens:** 1024 (good balance)

### Streamlit Configuration
- **Layout:** Wide
- **Port:** 8502 (default, customizable)
- **Theme:** Default Streamlit theme

---

## 🐛 Error Handling

- Missing API key → Error message with guidance
- Network errors → Graceful error display
- Code execution errors → Captured and displayed
- Invalid input → User-friendly warnings

---

## 🚀 Future Enhancements

Possible improvements:
- Multi-language support
- Custom difficulty levels
- Code quality analysis
- Real-time code execution results
- Export transcripts
- Interactive code editor
- Voice input support
- Quiz generation from conversations

---

## 📝 Notes

- All agent instructions are customizable in supervisor.py
- Model can be changed in the `__init__` method
- Temperature controls randomness (higher = more creative)
- Max tokens controls response length
- Streamlit hot-reloads on file changes

---

## ✅ Verification Checklist

- [x] supervisor.py - Sequential agent implementation
- [x] app.py - Streamlit UI with 7 tabs
- [x] requirements.txt - All dependencies listed
- [x] .env - API key configured
- [x] Error handling - Proper exception catching
- [x] UI/UX - Clear, organized interface
- [x] Code execution - Sandbox ready
- [x] Documentation - Complete and clear

---

**Created:** January 18, 2026
**Status:** ✅ Production Ready
**Access:** http://localhost:8502
