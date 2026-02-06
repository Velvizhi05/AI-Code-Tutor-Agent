"""
AI Code Tutor Pro - Enhanced Version with Auto-Fix & Chat Integration
Multi-language coding tutor with ACE editor, exam mode, and smart features
"""

import streamlit as st
from streamlit_ace import st_ace
from supervisor import route_query
from code_analyzer import CodeAnalyzer
from gtts import gTTS
from streamlit_mic_recorder import speech_to_text 
from streamlit_extras.let_it_rain import rain
import os
import io
import re
import requests
import random
import json
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

# --- APP CONFIG ---
st.set_page_config(
    page_title="AI Code Tutor Pro", 
    page_icon="⚡", 
    layout="wide", 
    initial_sidebar_state="expanded"
)

# --- MULTI-LANGUAGE EXECUTION ENGINE ---
def execute_remotely(code, language, user_input=""):
    """Execute code using Piston API with multi-language support"""
    
    lang_map = {
        "Python": {"language": "python", "version": "3.10.0"},
        "C++": {"language": "cpp", "version": "10.2.0"},
        "Java": {"language": "java", "version": "15.0.2"},
        "JavaScript": {"language": "javascript", "version": "18.15.0"},
        "C": {"language": "c", "version": "10.2.0"},
        "C#": {"language": "csharp", "version": "6.12.0"},
        "Go": {"language": "go", "version": "1.16.2"},
        "Rust": {"language": "rust", "version": "1.68.2"}
    }
    
    lang_data = lang_map.get(language, {"language": "python", "version": "*"})
    
    # Language-Specific Wrappers for simpler syntax support
    if language == "Java" and "class " not in code:
        code = f"public class Main {{ public static void main(String[] args) {{ {code} }} }}"
    elif language == "C#" and "static void Main" not in code:
        code = f"using System; class Program {{ static void Main(string[] args) {{ {code} }} }}"
    elif language == "C++" and "main(" not in code:
        code = f"#include <iostream>\nusing namespace std;\nint main() {{ {code} return 0; }}"
    elif language == "C" and "main(" not in code:
        code = f"#include <stdio.h>\nint main() {{ {code} return 0; }}"
    elif language == "JavaScript" and "require" not in code:
        code = f"const fs = require('fs'); const input = fs.readFileSync(0, 'utf8'); {code}"

    payload = {
        "language": lang_data["language"],
        "version": lang_data["version"],
        "files": [{"content": code}],
        "stdin": user_input
    }
    
    try:
        response = requests.post(
            "https://emkc.org/api/v2/piston/execute", 
            json=payload, 
            timeout=10
        )
        result = response.json()
        
        # Check for Compilation Errors
        compile_info = result.get("compile", {})
        if compile_info and compile_info.get("stderr"):
            return f"❌ Compilation Error:\n{compile_info['stderr']}"
            
        run_info = result.get("run", {})
        if run_info.get("stderr"):
            return f"❌ Runtime Error:\n{run_info['stderr']}"
            
        output = run_info.get("output", "✅ Execution finished.")
        return output if output.strip() else "✅ Code executed successfully (no output)"
        
    except requests.Timeout:
        return "❌ Execution timed out. Code might have an infinite loop."
    except Exception as e:
        return f"❌ Execution Engine Error: {str(e)}"

# --- AI CODE FIXER ---
def get_fixed_code(code, language, error_info):
    """Get AI-fixed code automatically"""
    
    from langchain_groq import ChatGroq
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.output_parsers import StrOutputParser
    
    api_key = os.getenv("GROQ_API_KEY")
    llm = ChatGroq(api_key=api_key, model="llama-3.3-70b-versatile", temperature=0.3)
    parser = StrOutputParser()
    
    errors = error_info.get("errors", [])
    if not errors:
        return code
    
    error_desc = "\n".join([f"- {e.get('type', 'Error')}: {e.get('message', '')}" for e in errors[:3]])
    
    fix_template = """You are a code fixing expert. Fix ONLY the errors in this {language} code.

Original Code:
```{language_lower}
{code}
```

Errors Found:
{errors}

Return ONLY the corrected code without any explanations, markdown formatting, or backticks.
Just return the pure fixed code that can be directly copied to the editor.
Keep the same structure and variable names. Fix ONLY what's broken."""
    
    prompt = ChatPromptTemplate.from_template(fix_template)
    chain = prompt | llm | parser
    
    try:
        fixed_code = chain.invoke({
            "language": language,
            "language_lower": language.lower(),
            "code": code,
            "errors": error_desc
        }).strip()
        
        # Remove markdown code blocks if present
        fixed_code = re.sub(r'^```[\w]*\n', '', fixed_code)
        fixed_code = re.sub(r'\n```$', '', fixed_code)
        
        return fixed_code
    except Exception as e:
        st.error(f"Auto-fix failed: {str(e)}")
        return code

# --- TEXT-TO-SPEECH FILTER ---
def speak(text):
    """Convert text to speech, filtering out code blocks and special characters"""
    
    # Remove code blocks
    clean_text = re.sub(r'```.*?```', '', text, flags=re.DOTALL)
    # Remove special markdown and symbols
    clean_text = re.sub(r'[^a-zA-Z0-9\s.,!?]', ' ', clean_text)
    # Remove extra whitespace
    clean_text = ' '.join(clean_text.split())
    
    if not clean_text.strip(): 
        return None
        
    try:
        tts = gTTS(text=clean_text, lang='en', slow=False)
        fp = io.BytesIO()
        tts.write_to_fp(fp)
        return fp.getvalue()
    except Exception as e:
        print(f"TTS Error: {e}")
        return None

# --- EXAM MODE FUNCTIONS ---
def start_exam(difficulty="Medium"):
    """Generate exam with multiple coding problems"""
    
    problems_count = {"Easy": 3, "Medium": 5, "Hard": 7}[difficulty]
    exam_problems = []
    
    for i in range(problems_count):
        seed = random.randint(1, 10000)
        level_multiplier = {"Easy": 1, "Medium": 2, "Hard": 3}[difficulty]
        
        prompt = f"""Generate a {difficulty} level coding challenge that is unique leetcode challenge (Seed: {seed}) suitable for difficulty level {level_multiplier}.

Provide ONLY:
1. Problem Title (one line)
2. Problem Description (2-5 sentences)
3. Example Input
4. Example Output
5.Example Explanation
6. Constraints

DO NOT provide solution or code. Format clearly."""
        
        with st.spinner(f"Generating problem {i+1}/{problems_count}..."):
            res = route_query(prompt, [])
            problem_text = next((v for k, v in res.items() if "_output" in k), f"Problem {i+1}")
            
        exam_problems.append({
            "id": i + 1,
            "problem": problem_text,
            "code": "",
            "submitted": False,
            "score": 0
        })
    
    return {
        "problems": exam_problems,
        "difficulty": difficulty,
        "start_time": datetime.now(),
        "submitted": False,
        "total_score": 0
    }

def grade_exam(exam_data, submitted_code):
    """Grade exam submissions based on code quality metrics"""
    
    total_score = 0
    
    for idx, problem in enumerate(exam_data["problems"]):
        if submitted_code[idx].strip():
            score = 0
            code = submitted_code[idx]
            
            # Grading criteria (10 points max per problem)
            if len(code) > 30: 
                score += 2  # Substantial code
            if any(keyword in code for keyword in ["def ", "function", "void", "public", "int main"]):
                score += 2  # Has function/method definition
            if "return" in code:
                score += 1  # Returns value
            if "#" in code or "//" in code or "/*" in code:
                score += 1  # Has comments
            if any(keyword in code for keyword in ["for", "while", "forEach", "map"]):
                score += 2  # Has loops/iteration
            if "if" in code:
                score += 2  # Has conditionals
            
            problem["score"] = min(score, 10)
            total_score += problem["score"]
        
        problem["code"] = submitted_code[idx]
        problem["submitted"] = True
    
    exam_data["total_score"] = total_score
    exam_data["submitted"] = True
    exam_data["end_time"] = datetime.now()
    
    return exam_data

# --- CUSTOM CSS STYLING ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;500;700&family=JetBrains+Mono:wght@400;700&display=swap');
    
    .stApp { 
        background: radial-gradient(circle at top right, #1e1b4b, #020617); 
        color: #f8fafc; 
        font-family: 'Space Grotesk', sans-serif; 
    }
    
    [data-testid="stSidebar"] { 
        background-color: rgba(15, 23, 42, 0.95); 
        border-right: 1px solid rgba(255, 255, 255, 0.1); 
    }
    
    /* Chat Messages */
    .message-user { 
        background: linear-gradient(135deg, #4338ca, #3730a3); 
        color: white; 
        padding: 15px 20px; 
        border-radius: 20px 20px 5px 20px; 
        margin: 10px 0 10px auto; 
        border: 1px solid rgba(255,255,255,0.1);
        max-width: 80%;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    .message-agent { 
        background: rgba(30, 41, 59, 0.7); 
        color: #e2e8f0; 
        padding: 15px 20px; 
        border-radius: 20px 20px 20px 5px; 
        margin: 10px auto 10px 0; 
        border: 1px solid rgba(255,255,255,0.05);
        max-width: 80%;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }

    /* Code Reference Badge */
   .code-reference {
        background: linear-gradient(135deg, #f59e0b, #d97706);
        color: white;
        padding: 8px 12px;
        border-radius: 8px;
        font-size: 0.75rem;
        font-weight: 700;
        display: inline-block;
        margin-bottom: 10px;
        border: 1px solid rgba(255,255,255,0.2);
    }
    /* Sidebar */
    .sidebar-history-item { 
        padding: 10px; 
        border-radius: 10px; 
        background: rgba(255,255,255,0.05); 
        margin-bottom: 8px; 
        border-left: 3px solid #7c3aed; 
        font-size: 0.85rem;
        cursor: pointer;
        transition: all 0.2s;
    }
    
    .sidebar-history-item:hover {
        background: rgba(255,255,255,0.1);
    }
    
    /* Editor Card */
    .editor-card { 
        background: rgba(30, 41, 59, 0.4); 
        border: 1px solid rgba(255, 255, 255, 0.1); 
        border-radius: 20px; 
        padding: 2rem; 
        backdrop-filter: blur(12px); 
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px rgba(0,0,0,0.2);
    }
    
    
    
    /* XP Bar */
    .xp-bar { 
        background: rgba(255,255,255,0.2); 
        border-radius: 20px; 
        height: 10px; 
        width: 100%; 
        margin-top: 8px; 
        overflow: hidden; 
    }
    
    .xp-progress { 
        background: linear-gradient(90deg, #22d3ee, #06b6d4); 
        height: 100%; 
        transition: width 1s ease;
        box-shadow: 0 0 10px rgba(34, 211, 238, 0.5);
    }
    
    /* Console Output */
    .console-box { 
        background: #0a0a0a; 
        border-radius: 12px; 
        padding: 20px; 
        font-family: 'JetBrains Mono', monospace; 
        color: #38bdf8; 
        border-left: 5px solid #38bdf8; 
        white-space: pre-wrap;
        box-shadow: inset 0 2px 8px rgba(0,0,0,0.5);
    }
    
    /* Badges */
    .badge { 
        display: inline-block; 
        padding: 6px 14px; 
        border-radius: 20px; 
        font-size: 0.75rem; 
        font-weight: 700; 
        margin-right: 6px; 
        margin-bottom: 6px; 
        border: 1px solid rgba(255,255,255,0.2); 
        background: rgba(255,255,255,0.05);
        transition: all 0.3s;
    }
    
    .badge-earned { 
        background: rgba(34, 211, 238, 0.2); 
        border-color: #22d3ee; 
        color: #22d3ee;
        box-shadow: 0 0 10px rgba(34, 211, 238, 0.3);
    }
    
    /* Exam Mode */
    .exam-mode-banner {
        background: linear-gradient(135deg, #ef4444, #dc2626);
        padding: 20px;
        border-radius: 15px;
        text-align: center;
        font-weight: 700;
        font-size: 1.2rem;
        margin-bottom: 25px;
        border: 2px solid rgba(255,255,255,0.2);
        box-shadow: 0 8px 16px rgba(239, 68, 68, 0.3);
    }
    
    .problem-card {
        background: rgba(30, 41, 59, 0.6);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 15px;
        padding: 20px;
        margin-bottom: 20px;
    }
    
    .score-display {
        background: linear-gradient(135deg, #10b981, #059669);
        padding: 30px;
        border-radius: 15px;
        text-align: center;
        font-size: 2rem;
        font-weight: 700;
        margin: 20px 0;
        box-shadow: 0 8px 16px rgba(16, 185, 129, 0.3);
    }
    
    /* Buttons */
    .stButton>button {
        border-radius: 10px;
        font-weight: 600;
        transition: all 0.3s;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.2);
    }
    
    /* Auto-fix Success */
    .fix-success {
        background: rgba(34, 197, 94, 0.1);
        border: 2px solid #22c55e;
        border-radius: 10px;
        padding: 15px;
        margin: 10px 0;
        color: #22c55e;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# --- SESSION STATE INITIALIZATION ---
if "xp" not in st.session_state: 
    st.session_state.xp = 0
    
if "badges" not in st.session_state: 
    st.session_state.badges = {
        "Bug Hunter": False, 
        "Polyglot": False, 
        "Code Master": False, 
        "Challenger": False,
        "Exam Ace": False,
        "Speed Coder": False,
        "Auto-Fixer": False
    }
    
if "chat_history" not in st.session_state: 
    st.session_state.chat_history = []
    
if "code_analyzer" not in st.session_state: 
    st.session_state.code_analyzer = CodeAnalyzer()
    
if "error_info" not in st.session_state: 
    st.session_state.error_info = None
    
if "complexity" not in st.session_state: 
    st.session_state.complexity = None
    
if "challenge" not in st.session_state: 
    st.session_state.challenge = None
    
if "hint_level" not in st.session_state: 
    st.session_state.hint_level = 0
    
if "exec_out" not in st.session_state: 
    st.session_state.exec_out = None
    
if "audio" not in st.session_state: 
    st.session_state.audio = None
    
if "celebrate" not in st.session_state: 
    st.session_state.celebrate = False
    
if "last_voice_input" not in st.session_state: 
    st.session_state.last_voice_input = ""
    
if "exam_mode" not in st.session_state: 
    st.session_state.exam_mode = False
    
if "exam_data" not in st.session_state: 
    st.session_state.exam_data = None
    
if "current_mode" not in st.session_state:
    st.session_state.current_mode = "Practice"
    
if "code_snippets" not in st.session_state:
    st.session_state.code_snippets = {}
    
if "stats" not in st.session_state:
    st.session_state.stats = {
        "problems_solved": 0,
        "exams_taken": 0,
        "hints_used": 0,
        "languages_used": set(),
        "total_runs": 0,
        "auto_fixes": 0
    }

if "current_language" not in st.session_state:
    st.session_state.current_language = "Python"

if "code_in_editor" not in st.session_state:
    st.session_state.code_in_editor = ""

# --- CELEBRATION ANIMATION ---
if st.session_state.celebrate:
    rain(emoji="🎉", font_size=50, falling_speed=2, animation_length="3s")
    st.session_state.celebrate = False

# --- SIDEBAR ---
with st.sidebar:
    st.markdown("## ⚙️ Settings")
    
    # Mode Selection
    st.markdown("### 🎯 Learning Mode")
    mode = st.radio(
        "Select Mode",
        ["Practice", "Challenge", "Exam"],
        index=["Practice", "Challenge", "Exam"].index(st.session_state.current_mode),
        label_visibility="collapsed",
        help="Choose your learning mode"
    )
    
    if mode != st.session_state.current_mode:
        st.session_state.current_mode = mode
        st.session_state.exam_mode = (mode == "Exam")
        st.rerun()
    
    st.markdown("---")
    
    # Teaching Style
    st.markdown("### 👩🏻‍🏫 Teaching Style")
    eli5_mode = st.toggle(
        "ELI5 Mode", 
        value=False,
        help="Explain Like I'm 5 - Simpler explanations"
    )
    show_hints = st.toggle(
        "Progressive Hints", 
        value=True,
        help="Enable step-by-step hints"
    )
    
    st.markdown("---")
    
    # Clear History Button
    st.markdown("### 🗑️ Actions")
    if st.button("🧹 Clear Chat History", use_container_width=True, type="secondary"):
        st.session_state.chat_history = []
        st.session_state.audio = None
        st.success("✅ Chat history cleared!")
        st.rerun()
    
    st.markdown("---")
    
    # Mode-Specific Settings
    if st.session_state.current_mode == "Challenge":
        st.markdown("### 🔥 Challenge Mode")
        if st.button("🎲 Random Challenge", use_container_width=True):
            with st.spinner("Generating challenge..."):
                seed = random.randint(1, 1000)
                level = st.session_state.xp // 100 + 1
                res = route_query(
                    f"Generate a random coding challenge (Seed: {seed}) for skill level {level}. "
                    f"Provide: Problem statement, Example Input, Example Output.explanation NO solution.", 
                    []
                )
                st.session_state.challenge = next(
                    (v for k, v in res.items() if "_output" in k), 
                    "Write a function to solve a coding problem."
                )
                st.session_state.xp += 10
                st.session_state.badges["Challenger"] = True
        
        if st.session_state.challenge:
            st.info(st.session_state.challenge)
    
    elif st.session_state.current_mode == "Exam":
        st.markdown("### 📝 Exam Mode")
        exam_difficulty = st.selectbox(
            "Difficulty", 
            ["Easy", "Medium", "Hard"],
            help="Choose exam difficulty"
        )
        
        if not st.session_state.exam_data or st.session_state.exam_data.get("submitted"):
            if st.button("🎓 Start New Exam", use_container_width=True, type="primary"):
                with st.spinner("Generating exam..."):
                    st.session_state.exam_data = start_exam(exam_difficulty)
                    st.session_state.stats["exams_taken"] += 1
                    st.rerun()
        else:
            time_elapsed = datetime.now() - st.session_state.exam_data["start_time"]
            minutes = time_elapsed.seconds // 60
            seconds = time_elapsed.seconds % 60
            st.info(f"⏱️ Time: {minutes}m {seconds}s")
    
    st.markdown("---")
    
    # Statistics
    st.markdown("### 📊 Your Progress")
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Problems", st.session_state.stats["problems_solved"])
        st.metric("Exams", st.session_state.stats["exams_taken"])
    with col2:
        st.metric("Hints", st.session_state.stats["hints_used"])
        st.metric("Fixes", st.session_state.stats["auto_fixes"])
    
    if st.session_state.stats["languages_used"]:
        langs = ', '.join(list(st.session_state.stats["languages_used"])[:3])
        st.markdown(f"**Languages:** {langs}")
    
    st.markdown("---")
    
    # Recent Questions
    st.markdown("### 🕒 Recent Questions")
    for msg in st.session_state.chat_history[-5:]:
        if msg["type"] == "user":
            preview = msg['content'][:35] + "..." if len(msg['content']) > 35 else msg['content']
            st.markdown(
                f"<div class='sidebar-history-item'>{preview}</div>", 
                unsafe_allow_html=True
            )

# --- HEADER ---
header_col1, header_col2 = st.columns([3, 1])

with header_col1:
    st.markdown(
        "<h1 style='font-weight:800; font-size: 2.8rem; margin-bottom: 0;'>"
        "AI CODE TUTOR <span style='color:#38bdf8'>PRO</span></h1>", 
        unsafe_allow_html=True
    )
    
    # Display badges
    badge_html = "".join([
        f"<span class='badge {'badge-earned' if earned else ''}'>{'⭐ ' if earned else ''}{badge}</span>" 
        for badge, earned in st.session_state.badges.items()
    ])
    st.markdown(badge_html, unsafe_allow_html=True)

with header_col2:
    level = (st.session_state.xp // 100) + 1
    progress = st.session_state.xp % 100
    st.markdown(
        f"<div class='level-card'>LEVEL {level}"
        f"<div class='xp-bar'><div class='xp-progress' style='width: {progress}%'></div></div>"
        f"<div style='font-size: 0.7rem; margin-top: 5px;'>{st.session_state.xp} XP</div>"
        f"</div>", 
        unsafe_allow_html=True
    )

# --- EXAM MODE INTERFACE ---
if st.session_state.current_mode == "Exam" and st.session_state.exam_data:
    exam = st.session_state.exam_data
    
    if not exam.get("submitted"):
        st.markdown(
            f"<div class='exam-mode-banner'>🎓 EXAM MODE - {exam['difficulty']} Level - "
            f"{len(exam['problems'])} Problems</div>", 
            unsafe_allow_html=True
        )
        
        submitted_codes = []
        
        # Display all problems
        for idx, problem in enumerate(exam["problems"]):
            with st.expander(f"📝 Problem {problem['id']}", expanded=(idx == 0)):
                st.markdown(
                    f"<div class='problem-card'>{problem['problem']}</div>", 
                    unsafe_allow_html=True
                )
                
                # ACE Editor for each problem
                code = st_ace(
                    value=problem.get("code", ""),
                    language="python",
                    theme="monokai",
                    height=250,
                    key=f"exam_editor_{idx}",
                    font_size=14,
                    show_gutter=True,
                    show_print_margin=False,
                    wrap=True
                )
                submitted_codes.append(code)
        
        # Submit Exam Button
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("📤 SUBMIT EXAM", use_container_width=True, type="primary"):
                graded_exam = grade_exam(exam, submitted_codes)
                st.session_state.exam_data = graded_exam
                st.session_state.xp += graded_exam["total_score"] * 10
                st.session_state.badges["Exam Ace"] = True
                st.session_state.celebrate = True
                st.rerun()
    
    else:
        # Display Results
        percentage = (exam['total_score'] / (len(exam['problems']) * 10)) * 100
        grade = "A+" if percentage >= 90 else "A" if percentage >= 80 else "B" if percentage >= 70 else "C" if percentage >= 60 else "D"
        
        st.markdown(
            f"<div class='score-display'>📊 Score: {exam['total_score']}/{len(exam['problems']) * 10} ({percentage:.1f}%) - Grade: {grade}</div>", 
            unsafe_allow_html=True
        )
        
        # Show each problem with score
        for problem in exam["problems"]:
            with st.expander(f"Problem {problem['id']} - Score: {problem['score']}/10"):
                st.markdown(f"**Problem:**\n{problem['problem']}")
                st.markdown("**Your Solution:**")
                st.code(problem['code'], language="python")

# --- PRACTICE/CHALLENGE MODE INTERFACE ---
else:
    st.markdown("<div class='editor-card'>", unsafe_allow_html=True)
    
    # Language Selection
    lang_themes = {
        "Python": "python",
        "C++": "c_cpp",
        "Java": "java",
        "JavaScript": "javascript",
        "C": "c_cpp",
        "C#": "csharp",
        "Go": "golang",
        "Rust": "rust"
    }
    
    selected_lang = st.selectbox(
        "🔧 Programming Language", 
        list(lang_themes.keys()),
        key="lang_select"
    )
    
    # Track language usage and update
    st.session_state.stats["languages_used"].add(selected_lang)
    st.session_state.current_language = selected_lang
    
    if len(st.session_state.stats["languages_used"]) >= 3:
        st.session_state.badges["Polyglot"] = True
    
    # Get current code from session state or editor
    current_code = st.session_state.code_snippets.get(selected_lang, "")
    
    # ACE Code Editor
    code_input = st_ace(
        value=current_code,
        language=lang_themes[selected_lang],
        theme="monokai",
        height=350,
        key="main_editor",
        font_size=14,
        show_gutter=True,
        show_print_margin=False,
        wrap=True,
        auto_update=True,
        placeholder=f"Write your {selected_lang} code here..."
    )
    
    # Save code snippet and update current code
    if code_input:
        st.session_state.code_snippets[selected_lang] = code_input
        st.session_state.code_in_editor = code_input
    
    # Program Input
   ##    "📝 Program Input (optional)", 
      #  placeholder="e.g., 10 20", 
      ##  )
    
    # Action Buttons Row 1
    btn_cols = st.columns(5)
    
    with btn_cols[0]:
        if st.button("▶️ RUN", use_container_width=True, type="primary"):
            if code_input and code_input.strip():
                st.session_state.hint_level = 0
                st.session_state.stats["total_runs"] += 1
                
                # Analyze code first
                st.session_state.error_info = st.session_state.code_analyzer.detect_error(
                    code_input, 
                    selected_lang
                )
                
                if not st.session_state.error_info["has_error"]:
                    # Execute code
                    st.session_state.exec_out = execute_remotely(
                        code_input, 
                        selected_lang, 
                        stdin_input
                    )
                    
                    # Check if execution was successful
                    if "❌" not in str(st.session_state.exec_out):
                        st.session_state.xp += 50
                        st.session_state.stats["problems_solved"] += 1
                        st.session_state.celebrate = True
                        
                        # Get complexity analysis
                        res_meta = route_query(
                            f"Briefly analyze Time and Space Complexity for this {selected_lang} code (2-3 sentences): {code_input[:500]}", 
                            []
                        )
                        st.session_state.complexity = next(
                            (v for k, v in res_meta.items() if "_output" in k), 
                            ""
                        )
                        
                        # Unlock badges
                        if st.session_state.stats["problems_solved"] >= 10:
                            st.session_state.badges["Code Master"] = True
                        if st.session_state.stats["total_runs"] >= 20:
                            st.session_state.badges["Speed Coder"] = True
                else:
                    st.session_state.badges["Bug Hunter"] = True
                
                st.rerun()
            else:
                st.warning("⚠️ Please write some code first!")
    
    with btn_cols[1]:
        if st.button("🔍 ANALYZE", use_container_width=True):
            if code_input and code_input.strip():
                st.session_state.error_info = st.session_state.code_analyzer.detect_error(
                    code_input, 
                    selected_lang
                )
                st.rerun()
            else:
                st.warning("⚠️ Please write some code first!")
    
    # AUTO-FIX BUTTON - NEW FEATURE!
    with btn_cols[2]:
        if st.button("🔧 AUTO-FIX", use_container_width=True, type="secondary"):
            if st.session_state.error_info and st.session_state.error_info["has_error"]:
                with st.spinner("🤖 AI is fixing your code..."):
                    fixed_code = get_fixed_code(
                        code_input, 
                        selected_lang, 
                        st.session_state.error_info
                    )
                    
                    # Update the code in session state
                    st.session_state.code_snippets[selected_lang] = fixed_code
                    st.session_state.stats["auto_fixes"] += 1
                    st.session_state.badges["Auto-Fixer"] = True
                    st.session_state.xp += 20
                    
                    st.success("✅ Code automatically fixed! Check the editor.")
                    st.rerun()
            else:
                st.info("Run ANALYZE first to detect errors!")
    
    # Hint buttons (only if hints enabled)
    if show_hints:
        with btn_cols[3]:
            if st.button("💡 HINT 1", use_container_width=True):
                if st.session_state.error_info:
                    st.session_state.hint_level = 1
                    st.session_state.stats["hints_used"] += 1
                else:
                    st.info("Run ANALYZE first to get hints!")
        
        with btn_cols[4]:
            if st.button("💡 HINT 2", use_container_width=True):
                if st.session_state.error_info:
                    st.session_state.hint_level = 2
                    st.session_state.stats["hints_used"] += 1
                else:
                    st.info("Run ANALYZE first to get hints!")
    
    # Action Buttons Row 2 - Solution
    if show_hints and st.session_state.current_mode != "Exam":
        col_center = st.columns([2, 1, 2])[1]
        with col_center:
            if st.button("✅ FULL SOLUTION", use_container_width=True):
                if st.session_state.error_info:
                    st.session_state.hint_level = 3
                    st.session_state.stats["hints_used"] += 1
                else:
                    st.info("Run ANALYZE first to get the solution!")
    
    # Display Results
    if st.session_state.error_info:
        info = st.session_state.error_info
        
        if info["has_error"]:
            st.error(f"⚠️ {info['error_count']} error(s) detected in your {selected_lang} code")
            
            # Show errors
            for idx, error in enumerate(info["errors"][:3]):  # Show max 3 errors
                error_type = error.get("type", "Error")
                error_msg = error.get("message", "Unknown error")
                error_line = f" (Line {error['line']})" if error.get('line') else ""
                st.warning(f"**{error_type}**{error_line}: {error_msg}")
            
            if show_hints:
                if st.session_state.hint_level >= 1:
                    st.info(st.session_state.code_analyzer.get_hint_1(info, selected_lang))
                
                if st.session_state.hint_level >= 2:
                    st.warning(st.session_state.code_analyzer.get_hint_2(info, selected_lang))
                
                if st.session_state.hint_level >= 3 and st.session_state.current_mode != "Exam":
                    st.success(st.session_state.code_analyzer.get_full_solution(info, selected_lang))
        else:
            # No errors found
            if st.session_state.exec_out:
                if "❌" in str(st.session_state.exec_out):
                    st.error(st.session_state.exec_out)
                else:
                    st.success("✨ Code executed successfully!")
                    st.markdown(
                        f"<div class='console-box'>{st.session_state.exec_out}</div>", 
                        unsafe_allow_html=True
                    )
                    
                    # Show complexity analysis
                    if st.session_state.complexity:
                        with st.expander("📊 Performance Analysis"):
                            st.markdown(st.session_state.complexity)
            else:
                st.success("✅ No syntax errors detected!")
    
    st.markdown("</div>", unsafe_allow_html=True)

# --- CHAT INTERFACE WITH CODE INTEGRATION ---
st.markdown("### 💬 Ask Your AI Tutor")
st.markdown("Have a question about your code or coding in general? Ask me anything!")

# Display chat history
for msg in st.session_state.chat_history:
    style = "message-user" if msg["type"] == "user" else "message-agent"
    
    # Show code reference badge if this was about editor code
    content = msg['content']
    if msg.get('has_code_reference'):
        st.markdown(
            f"<div class='code-reference'>📝 About your {st.session_state.current_language} code</div>", 
            unsafe_allow_html=True
        )
    
    st.markdown(f"<div class='{style}'>{content}</div>", unsafe_allow_html=True)

# Voice and text input
col_voice, col_code_btn, col_input = st.columns([1, 1, 8])

with col_voice:
    try:
        captured_text = speech_to_text(
            language='en', 
            start_prompt="🎤", 
            stop_prompt="🛑", 
            key="stt"
        )
    except:
        captured_text = None

# NEW FEATURE: Send current code to chat
with col_code_btn:
    if st.button("📤 Send Code", help="Ask AI about your current code in editor"):
        if st.session_state.code_in_editor:
            auto_question = f"I wrote this {st.session_state.current_language} code:\n\n```{st.session_state.current_language.lower()}\n{st.session_state.code_in_editor[:500]}\n```\n\nCan you review it and explain what it does?"
            
            st.session_state.chat_history.append({
                "type": "user", 
                "content": auto_question,
                "has_code_reference": True
            })
            
            with st.spinner("🤔 Analyzing your code..."):
                res = route_query(auto_question, st.session_state.chat_history[:-1])
                ans = next(
                    (v for k, v in res.items() if "_output" in k), 
                    "I'm analyzing your code!"
                )
                
                st.session_state.chat_history.append({
                    "type": "agent", 
                    "content": ans,
                    "has_code_reference": True
                })
                
                st.session_state.audio = speak(ans)
                st.session_state.xp += 10
                st.rerun()
        else:
            st.warning("Write some code in the editor first!")

# Chat input
query = st.chat_input("💭 Ask about your code, programming concepts, or get help...")

# Determine final query
final_query = query if query else (
    captured_text if captured_text and captured_text != st.session_state.last_voice_input else None
)

if final_query:
    # Check if user is asking about their code
    has_code_reference = False
    enhanced_query = final_query
    
    # Detect if asking about "my code", "this code", "the code", etc.
    code_keywords = ["my code", "this code", "the code", "above code", "code i wrote", "code in editor"]
    if any(keyword in final_query.lower() for keyword in code_keywords) and st.session_state.code_in_editor:
        has_code_reference = True
        enhanced_query = f"User's {st.session_state.current_language} code:\n```{st.session_state.current_language.lower()}\n{st.session_state.code_in_editor[:500]}\n```\n\nUser's question: {final_query}"
    
    # Apply ELI5 mode if enabled
    if eli5_mode:
        enhanced_query = f"Explain in very simple terms (like I'm 5 years old): {enhanced_query}"
    
    # Add to chat history
    st.session_state.chat_history.append({
        "type": "user", 
        "content": final_query,
        "has_code_reference": has_code_reference
    })
    st.session_state.xp += 5
    
    # Get AI response
    with st.spinner("🤔 Thinking..."):
        res = route_query(enhanced_query, st.session_state.chat_history[:-1])
        ans = next(
            (v for k, v in res.items() if "_output" in k), 
            "I'm ready to help! Could you rephrase your question?"
        )
        
        # Add response to history
        st.session_state.chat_history.append({
            "type": "agent", 
            "content": ans,
            "has_code_reference": has_code_reference
        })
        
        # Generate audio
        st.session_state.audio = speak(ans)
        st.session_state.last_voice_input = captured_text if captured_text else ""
        st.rerun()

# Play audio if available
if st.session_state.audio:
    st.audio(st.session_state.audio, format="audio/mp3", autoplay=True)
    st.session_state.audio = None

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #64748b; font-size: 0.85rem;'>"
    "💡 Tip: Use AUTO-FIX to instantly fix errors, or click 'Send Code' to ask AI about your code! | "
    "Made with ❤️ using Streamlit & Groq"
    "</div>",
    unsafe_allow_html=True
)