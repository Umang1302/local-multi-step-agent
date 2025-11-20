# Code Generator Agent - Prompt & Response Walkthrough

This document walks through the agent's workflow with example prompts and responses at each step.

## 🔄 Agent Workflow

```
User Input → Planning → Show Plan → Execute Steps (loop) → Finalize & Save
```

---

## 📝 Example User Request

**User Prompt:**
```
"Create a simple todo list app with add and delete functionality"
```

---

## Phase 1: Planning Node

### 🔹 Prompt Sent to LLM

**System Message:**
```
You are a helpful web development planning assistant.
```

**User Message:**
```
You are an expert web developer. Given the user's request, create a detailed 
step-by-step plan to build the requested website/component.

User Request: Create a simple todo list app with add and delete functionality

Create a plan with 3-5 specific steps. Each step should be clear and actionable.
Format your response as a JSON list of strings, like this:
["Step 1: ...", "Step 2: ...", "Step 3: ..."]

Only return the JSON array, nothing else.
```

### 🔸 Expected LLM Response

```json
[
  "Step 1: Create HTML structure with input field, button, and list container",
  "Step 2: Design CSS for modern styling and layout",
  "Step 3: Implement JavaScript for add and delete functionality",
  "Step 4: Add local storage to persist todos across page reloads"
]
```

### 📊 What Gets Logged

```json
{
  "step": "Planning",
  "timestamp": "2025-11-20T10:30:00.000Z",
  "prompt": "<full prompt text>",
  "system_message": "You are a helpful web development planning assistant.",
  "response": "<full JSON array>",
  "response_length": 234,
  "parsed_plan": [
    "Step 1: Create HTML structure with input field, button, and list container",
    "Step 2: Design CSS for modern styling and layout",
    "Step 3: Implement JavaScript for add and delete functionality",
    "Step 4: Add local storage to persist todos across page reloads"
  ]
}
```

### 🖥️ Console Output

```
[THINKING] Analyzing your request and creating a plan...

[PROMPT LOG]
   System: You are a helpful web development planning assistant.
   User Prompt Length: 423 characters

[LLM RESPONSE LOG]
   Response Length: 234 characters
   Response Preview: ["Step 1: Create HTML structure with input field, button, 
   and list container", "Step 2: Design CSS for modern styling and layout", ...

[PLAN] Here's how I'll build your project:

  1. Step 1: Create HTML structure with input field, button, and list container
  2. Step 2: Design CSS for modern styling and layout
  3. Step 3: Implement JavaScript for add and delete functionality
  4. Step 4: Add local storage to persist todos across page reloads

============================================================
[START] Starting execution...
```

---

## Phase 2: Execution Step 1

### 🔹 Prompt Sent to LLM

**System Message:**
```
You are an expert web developer who generates clean, modern, and functional code.
```

**User Message:**
```
You are generating code for a web project step by step.

User's Original Request: Create a simple todo list app with add and delete functionality

Full Plan:
1. Step 1: Create HTML structure with input field, button, and list container
2. Step 2: Design CSS for modern styling and layout
3. Step 3: Implement JavaScript for add and delete functionality
4. Step 4: Add local storage to persist todos across page reloads

Current Step: Step 1: Create HTML structure with input field, button, and list container

Previously generated code:
HTML: No
CSS: No
JavaScript: No

For this step, generate or update the necessary code (HTML, CSS, or JavaScript).
Return your response in this JSON format:
{
    "html": "full HTML code here or empty string if not needed",
    "css": "full CSS code here or empty string if not needed", 
    "js": "full JavaScript code here or empty string if not needed",
    "explanation": "Brief explanation of what you did"
}

Important:
- Generate COMPLETE code, not snippets
- If a file was already generated, you can update it or leave it as is
- HTML should be a complete valid HTML5 document
- CSS should be complete styling
- JavaScript should be complete and functional

Only return the JSON object, nothing else.
```

### 🔸 Expected LLM Response

```json
{
  "html": "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n    <meta charset=\"UTF-8\">\n    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">\n    <title>Todo List</title>\n    <link rel=\"stylesheet\" href=\"style.css\">\n</head>\n<body>\n    <div class=\"container\">\n        <h1>My Todo List</h1>\n        <div class=\"input-section\">\n            <input type=\"text\" id=\"todoInput\" placeholder=\"Add a new task...\">\n            <button id=\"addBtn\">Add</button>\n        </div>\n        <ul id=\"todoList\"></ul>\n    </div>\n    <script src=\"script.js\"></script>\n</body>\n</html>",
  "css": "",
  "js": "",
  "explanation": "Created HTML5 document with semantic structure including input field, add button, and list container"
}
```

### 📊 What Gets Logged

```json
{
  "step": "Execution Step 1",
  "step_description": "Step 1: Create HTML structure with input field, button, and list container",
  "timestamp": "2025-11-20T10:30:15.000Z",
  "prompt": "<full prompt text>",
  "system_message": "You are an expert web developer who generates clean, modern, and functional code.",
  "response": "<full JSON object>",
  "response_length": 845,
  "parsed_result": {
    "html_generated": true,
    "css_generated": false,
    "js_generated": false,
    "explanation": "Created HTML5 document with semantic structure including input field, add button, and list container"
  }
}
```

### 🖥️ Console Output

```
[EXECUTING STEP 1/4] Step 1: Create HTML structure with input field, button, and list container

[PROMPT LOG]
   Step: 1/4
   Prompt Length: 1245 characters
   Context: 0 characters

[LLM RESPONSE LOG]
   Response Length: 845 characters
   HTML: [YES] (645 chars)
   CSS: [ NO] (0 chars)
   JS: [ NO] (0 chars)

   [OK] Created HTML5 document with semantic structure including input field, add button, and list container
```

---

## Phase 3: Execution Step 2

### 🔹 Prompt Sent to LLM

**System Message:**
```
You are an expert web developer who generates clean, modern, and functional code.
```

**User Message:**
```
You are generating code for a web project step by step.

User's Original Request: Create a simple todo list app with add and delete functionality

Full Plan:
1. Step 1: Create HTML structure with input field, button, and list container
2. Step 2: Design CSS for modern styling and layout
3. Step 3: Implement JavaScript for add and delete functionality
4. Step 4: Add local storage to persist todos across page reloads

Previously completed:
- Step 1: Create HTML structure with input field, button, and list container

Current Step: Step 2: Design CSS for modern styling and layout

Previously generated code:
HTML: Yes
CSS: No
JavaScript: No

For this step, generate or update the necessary code (HTML, CSS, or JavaScript).
Return your response in this JSON format:
{
    "html": "full HTML code here or empty string if not needed",
    "css": "full CSS code here or empty string if not needed", 
    "js": "full JavaScript code here or empty string if not needed",
    "explanation": "Brief explanation of what you did"
}

Important:
- Generate COMPLETE code, not snippets
- If a file was already generated, you can update it or leave it as is
- HTML should be a complete valid HTML5 document
- CSS should be complete styling
- JavaScript should be complete and functional

Only return the JSON object, nothing else.
```

### 🔸 Expected LLM Response

```json
{
  "html": "",
  "css": "* {\n    margin: 0;\n    padding: 0;\n    box-sizing: border-box;\n}\n\nbody {\n    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;\n    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);\n    min-height: 100vh;\n    display: flex;\n    justify-content: center;\n    align-items: center;\n    padding: 20px;\n}\n\n.container {\n    background: white;\n    padding: 30px;\n    border-radius: 15px;\n    box-shadow: 0 10px 40px rgba(0,0,0,0.2);\n    width: 100%;\n    max-width: 500px;\n}\n\nh1 {\n    color: #333;\n    margin-bottom: 20px;\n    text-align: center;\n}\n\n.input-section {\n    display: flex;\n    gap: 10px;\n    margin-bottom: 20px;\n}\n\n#todoInput {\n    flex: 1;\n    padding: 12px;\n    border: 2px solid #e0e0e0;\n    border-radius: 8px;\n    font-size: 16px;\n}\n\n#addBtn {\n    padding: 12px 24px;\n    background: #667eea;\n    color: white;\n    border: none;\n    border-radius: 8px;\n    cursor: pointer;\n    font-size: 16px;\n    transition: background 0.3s;\n}\n\n#addBtn:hover {\n    background: #5568d3;\n}\n\n#todoList {\n    list-style: none;\n}\n\n.todo-item {\n    display: flex;\n    justify-content: space-between;\n    align-items: center;\n    padding: 12px;\n    background: #f9f9f9;\n    margin-bottom: 10px;\n    border-radius: 8px;\n    transition: transform 0.2s;\n}\n\n.todo-item:hover {\n    transform: translateX(5px);\n}\n\n.delete-btn {\n    background: #ff6b6b;\n    color: white;\n    border: none;\n    padding: 6px 12px;\n    border-radius: 5px;\n    cursor: pointer;\n}\n\n.delete-btn:hover {\n    background: #ee5a52;\n}",
  "js": "",
  "explanation": "Added modern CSS with gradient background, card layout, flexbox styling, and hover effects"
}
```

### 📊 What Gets Logged

```json
{
  "step": "Execution Step 2",
  "step_description": "Step 2: Design CSS for modern styling and layout",
  "timestamp": "2025-11-20T10:30:25.000Z",
  "prompt": "<full prompt text>",
  "system_message": "You are an expert web developer who generates clean, modern, and functional code.",
  "response": "<full JSON object>",
  "response_length": 1845,
  "parsed_result": {
    "html_generated": false,
    "css_generated": true,
    "js_generated": false,
    "explanation": "Added modern CSS with gradient background, card layout, flexbox styling, and hover effects"
  }
}
```

### 🖥️ Console Output

```
[EXECUTING STEP 2/4] Step 2: Design CSS for modern styling and layout

[PROMPT LOG]
   Step: 2/4
   Prompt Length: 1380 characters
   Context: 78 characters

[LLM RESPONSE LOG]
   Response Length: 1845 characters
   HTML: [ NO] (0 chars)
   CSS: [YES] (1685 chars)
   JS: [ NO] (0 chars)

   [OK] Added modern CSS with gradient background, card layout, flexbox styling, and hover effects
```

---

## Phase 4: Execution Step 3

### 🔹 Prompt Sent to LLM

**User Message includes:**
```
Previously completed:
- Step 1: Create HTML structure with input field, button, and list container
- Step 2: Design CSS for modern styling and layout

Current Step: Step 3: Implement JavaScript for add and delete functionality

Previously generated code:
HTML: Yes
CSS: Yes
JavaScript: No
```

### 🔸 Expected LLM Response

```json
{
  "html": "",
  "css": "",
  "js": "// Get elements\nconst todoInput = document.getElementById('todoInput');\nconst addBtn = document.getElementById('addBtn');\nconst todoList = document.getElementById('todoList');\n\n// Add todo function\nfunction addTodo() {\n    const todoText = todoInput.value.trim();\n    \n    if (todoText === '') {\n        alert('Please enter a task!');\n        return;\n    }\n    \n    // Create list item\n    const li = document.createElement('li');\n    li.className = 'todo-item';\n    \n    // Create span for text\n    const span = document.createElement('span');\n    span.textContent = todoText;\n    \n    // Create delete button\n    const deleteBtn = document.createElement('button');\n    deleteBtn.textContent = 'Delete';\n    deleteBtn.className = 'delete-btn';\n    deleteBtn.onclick = function() {\n        li.remove();\n        saveTodos();\n    };\n    \n    // Append elements\n    li.appendChild(span);\n    li.appendChild(deleteBtn);\n    todoList.appendChild(li);\n    \n    // Clear input\n    todoInput.value = '';\n    \n    // Save to storage (will be implemented in next step)\n    saveTodos();\n}\n\n// Event listeners\naddBtn.addEventListener('click', addTodo);\n\ntodoInput.addEventListener('keypress', function(e) {\n    if (e.key === 'Enter') {\n        addTodo();\n    }\n});\n\n// Placeholder for save function\nfunction saveTodos() {\n    // Will be implemented in next step\n}",
  "explanation": "Implemented complete JavaScript functionality for adding and deleting todos with event listeners and DOM manipulation"
}
```

### 🖥️ Console Output

```
[EXECUTING STEP 3/4] Step 3: Implement JavaScript for add and delete functionality

[PROMPT LOG]
   Step: 3/4
   Prompt Length: 1520 characters
   Context: 156 characters

[LLM RESPONSE LOG]
   Response Length: 1456 characters
   HTML: [ NO] (0 chars)
   CSS: [ NO] (0 chars)
   JS: [YES] (1245 chars)

   [OK] Implemented complete JavaScript functionality for adding and deleting todos with event listeners and DOM manipulation
```

---

## Phase 5: Execution Step 4

### 🔹 Prompt Sent to LLM

**User Message includes:**
```
Previously completed:
- Step 1: Create HTML structure with input field, button, and list container
- Step 2: Design CSS for modern styling and layout
- Step 3: Implement JavaScript for add and delete functionality

Current Step: Step 4: Add local storage to persist todos across page reloads

Previously generated code:
HTML: Yes
CSS: Yes
JavaScript: Yes
```

### 🔸 Expected LLM Response

```json
{
  "html": "",
  "css": "",
  "js": "<Updated JavaScript with localStorage implementation>",
  "explanation": "Added localStorage functionality to save and load todos automatically"
}
```

---

## Phase 6: Finalization

### 🖥️ Console Output

```
============================================================
[FINALIZING] Saving generated files...

   ✅ Created: test_output/index.html
   ✅ Created: test_output/style.css
   ✅ Created: test_output/script.js
   [LOG] Created: test_output/agent_logs.json
   [LOG] Created: test_output/agent_logs.txt

[SUCCESS] Generated 3 file(s) in 'test_output/'

[OPEN] test_output/index.html in your browser to view the result!
```

---

## 📄 Generated Log Files

### agent_logs.json (Machine-Readable)

```json
{
  "user_prompt": "Create a simple todo list app with add and delete functionality",
  "plan": [
    "Step 1: Create HTML structure with input field, button, and list container",
    "Step 2: Design CSS for modern styling and layout",
    "Step 3: Implement JavaScript for add and delete functionality",
    "Step 4: Add local storage to persist todos across page reloads"
  ],
  "total_steps": 4,
  "logs": [
    {
      "step": "Planning",
      "timestamp": "2025-11-20T10:30:00.000Z",
      "prompt": "...",
      "system_message": "...",
      "response": "...",
      "response_length": 234,
      "parsed_plan": [...]
    },
    {
      "step": "Execution Step 1",
      "step_description": "...",
      "timestamp": "2025-11-20T10:30:15.000Z",
      "prompt": "...",
      "response": "...",
      "parsed_result": {...}
    }
    // ... more entries
  ],
  "files_created": ["test_output/index.html", "test_output/style.css", "test_output/script.js"],
  "timestamp": "2025-11-20T10:30:45.000Z"
}
```

### agent_logs.txt (Human-Readable)

```
================================================================================
CODE GENERATOR AGENT - EXECUTION LOG
================================================================================

User Prompt: Create a simple todo list app with add and delete functionality
Timestamp: 2025-11-20T10:30:45.000Z
Model: qwen2.5:3b
Total Steps: 4

================================================================================
PLAN
================================================================================
1. Step 1: Create HTML structure with input field, button, and list container
2. Step 2: Design CSS for modern styling and layout
3. Step 3: Implement JavaScript for add and delete functionality
4. Step 4: Add local storage to persist todos across page reloads

================================================================================
LOG ENTRY 1: Planning
================================================================================
Timestamp: 2025-11-20T10:30:00.000Z

--- PROMPT ---
System Message: You are a helpful web development planning assistant.

You are an expert web developer. Given the user's request, create a detailed 
step-by-step plan to build the requested website/component.

User Request: Create a simple todo list app with add and delete functionality

Create a plan with 3-5 specific steps. Each step should be clear and actionable.
Format your response as a JSON list of strings, like this:
["Step 1: ...", "Step 2: ...", "Step 3: ..."]

Only return the JSON array, nothing else.

--- RESPONSE ---
Length: 234 characters

["Step 1: Create HTML structure with input field, button, and list container",
 "Step 2: Design CSS for modern styling and layout", ...]

--- PARSED RESULT ---
{
  "parsed_plan": [...]
}


================================================================================
LOG ENTRY 2: Execution Step 1
================================================================================
Timestamp: 2025-11-20T10:30:15.000Z
Step Description: Step 1: Create HTML structure with input field, button, and list container

--- PROMPT ---
System Message: You are an expert web developer who generates clean, modern, and functional code.

<Full execution prompt here>

--- RESPONSE ---
Length: 845 characters

{
  "html": "<!DOCTYPE html>...",
  "css": "",
  "js": "",
  "explanation": "Created HTML5 document with semantic structure..."
}

--- PARSED RESULT ---
{
  "html_generated": true,
  "css_generated": false,
  "js_generated": false,
  "explanation": "Created HTML5 document with semantic structure including input field, add button, and list container"
}

... [more log entries for steps 2, 3, 4]

================================================================================
FILES CREATED
================================================================================
- test_output/index.html
- test_output/style.css
- test_output/script.js
```

---

## 🔑 Key Points

1. **Planning Phase**: LLM receives the user request and generates a JSON array of steps
2. **Execution Phases**: Each step receives:
   - Original user request
   - Full plan
   - Current step
   - Previous completions
   - Status of existing code
3. **LLM Response Format**: Always expects JSON with `html`, `css`, `js`, and `explanation` fields
4. **Logging**: Every prompt and response is logged with timestamps and metadata
5. **Console Output**: Real-time feedback showing what's being sent/received
6. **Final Logs**: Both JSON (for parsing) and TXT (for human reading) formats

---

## 🎯 Benefits of This Approach

✅ **Transparency**: See exactly what the agent is thinking and doing
✅ **Debugging**: Easy to identify where things went wrong
✅ **Learning**: Understand how to prompt LLMs effectively
✅ **Reproducibility**: Logs can be used to replay or analyze sessions
✅ **Iteration**: Each step builds on previous work, maintaining context


