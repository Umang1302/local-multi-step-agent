"""
Code Generator Agent using LangChain and LangGraph
This agent plans and executes code generation step by step, similar to Cursor AI
"""

import os
from typing import TypedDict, List, Annotated
from langgraph.graph import StateGraph, END
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage
import json
from datetime import datetime

# Configuration
OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
MODEL_NAME = os.environ.get("MODEL", "qwen2.5:3b")


class AgentState(TypedDict):
    """State of the agent throughout the workflow"""
    user_prompt: str
    plan: List[str]
    current_step: int
    completed_steps: List[dict]
    html_code: str
    css_code: str
    js_code: str
    files_created: List[str]
    output_dir: str
    logs: List[dict]  # Log of all prompts and responses
    enable_logging: bool  # Whether to save logs to file


class CodeGeneratorAgent:
    """Agent that generates HTML, CSS, and JavaScript code step by step"""
    
    def __init__(self, model_name: str = None, enable_logging: bool = True):
        """
        Initialize the agent with a language model
        
        Args:
            model_name: Name of the Ollama model (defaults to MODEL env var or qwen2.5:3b)
            enable_logging: Whether to log prompts and responses (default: True)
        """
        if model_name is None:
            model_name = MODEL_NAME
        
        self.llm = ChatOllama(
            model=model_name,
            base_url=OLLAMA_HOST,
            temperature=0.7
        )
        self.enable_logging = enable_logging
        
        # Build the graph
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow"""
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("plan", self.plan_node)
        workflow.add_node("show_plan", self.show_plan_node)
        workflow.add_node("execute_step", self.execute_step_node)
        workflow.add_node("finalize", self.finalize_node)
        
        # Define edges
        workflow.set_entry_point("plan")
        workflow.add_edge("plan", "show_plan")
        workflow.add_edge("show_plan", "execute_step")
        workflow.add_conditional_edges(
            "execute_step",
            self.should_continue,
            {
                "continue": "execute_step",
                "finalize": "finalize"
            }
        )
        workflow.add_edge("finalize", END)
        
        return workflow.compile()
    
    def plan_node(self, state: AgentState) -> AgentState:
        """Planning node: Generate a step-by-step plan for code generation"""
        print("\n[THINKING] Analyzing your request and creating a plan...\n")
        
        planning_prompt = f"""You are an expert web developer. Given the user's request, create a detailed step-by-step plan to build the requested website/component.

User Request: {state['user_prompt']}

IMPORTANT: You MUST follow this order:
1. First step: Create the HTML structure
2. Second step: Create the CSS styling
3. Third step: Create the JavaScript functionality

Create a plan with exactly 3 steps following this order. Each step should be clear and actionable.
Format your response as a JSON list of strings, like this:
["Step 1: Create HTML structure with...", "Step 2: Create CSS styling with...", "Step 3: Create JavaScript functionality for..."]

Only return the JSON array, nothing else."""

        # Log the prompt
        log_entry = {
            "step": "Planning",
            "timestamp": datetime.now().isoformat(),
            "prompt": planning_prompt,
            "system_message": "You are a helpful web development planning assistant."
        }
        
        print("[PROMPT LOG]")
        print(f"   System: {log_entry['system_message']}")
        print(f"   User Prompt Length: {len(planning_prompt)} characters\n")
        
        response = self.llm.invoke([
            SystemMessage(content="You are a helpful web development planning assistant."),
            HumanMessage(content=planning_prompt)
        ])
        
        # Extract plan from response
        try:
            if hasattr(response, 'content'):
                plan_text = response.content
            else:
                plan_text = str(response)
            
            # Log the response
            log_entry["response"] = plan_text
            log_entry["response_length"] = len(plan_text)
            
            print("[LLM RESPONSE LOG]")
            print(f"   Response Length: {len(plan_text)} characters")
            print(f"   Response Preview: {plan_text[:200]}...")
            print()
            
            # Try to parse as JSON
            # First, check if it's wrapped in markdown code blocks
            json_text = plan_text.strip()
            if json_text.startswith('```'):
                # Extract content between code blocks
                lines = json_text.split('\n')
                # Remove first line (```json or ```)
                lines = lines[1:]
                # Find closing ```
                try:
                    end_idx = lines.index('```')
                    json_text = '\n'.join(lines[:end_idx])
                except ValueError:
                    # No closing ```, take everything after first line
                    json_text = '\n'.join(lines)
            
            plan = json.loads(json_text)
        except json.JSONDecodeError:
            # Fallback: split by newlines
            print(f"   [WARN] Could not parse plan as JSON, using line-by-line fallback")
            lines = plan_text.strip().split('\n')
            plan = [line.strip() for line in lines if line.strip() and not line.strip().startswith('#')]
        
        log_entry["parsed_plan"] = plan
        
        if 'logs' not in state:
            state['logs'] = []
        state['logs'].append(log_entry)
        
        state['plan'] = plan
        state['current_step'] = 0
        state['completed_steps'] = []
        
        return state
    
    def show_plan_node(self, state: AgentState) -> AgentState:
        """Display the plan to the user"""
        print("[PLAN] Here's how I'll build your project:\n")
        for i, step in enumerate(state['plan'], 1):
            print(f"  {i}. {step}")
        print("\n" + "="*60)
        print("[START] Starting execution...\n")
        
        return state
    
    def execute_step_node(self, state: AgentState) -> AgentState:
        """Execute the current step in the plan"""
        step_num = state['current_step']
        
        if step_num >= len(state['plan']):
            return state
        
        current_step = state['plan'][step_num]
        print(f"\n[EXECUTING STEP {step_num + 1}/{len(state['plan'])}] {current_step}\n")
        
        # Build context from previous steps
        context = ""
        if state['completed_steps']:
            context = "Previously completed:\n"
            for completed in state['completed_steps']:
                context += f"- {completed['step']}\n"
        
        # Determine what to generate based on step
        execution_prompt = f"""You are generating code for a web project step by step.

User's Original Request: {state['user_prompt']}

Full Plan:
{chr(10).join(f"{i+1}. {s}" for i, s in enumerate(state['plan']))}

{context}

Current Step: {current_step}

Previously generated code:
HTML: {"Yes" if state.get('html_code') else "No"}
CSS: {"Yes" if state.get('css_code') else "No"}
JavaScript: {"Yes" if state.get('js_code') else "No"}

IMPORTANT GENERATION ORDER:
- Step 1 should ONLY generate HTML (leave css and js empty)
- Step 2 should ONLY generate CSS (leave html and js empty, unless HTML needs update)
- Step 3 should ONLY generate JavaScript (leave html and css empty, unless they need update)

For this step, generate the appropriate code following the order above.
Return your response in this JSON format:
{{
    "html": "full HTML code here or empty string if not generating HTML in this step",
    "css": "full CSS code here or empty string if not generating CSS in this step", 
    "js": "full JavaScript code here or empty string if not generating JS in this step",
    "explanation": "Brief explanation of what you did"
}}

Important:
- Generate COMPLETE code, not snippets
- Follow the generation order: HTML first, then CSS, then JavaScript
- HTML should be a complete valid HTML5 document with proper structure
- CSS should be complete styling for all HTML elements
- JavaScript should be complete and functional
- Each step focuses on ONE type of file (HTML, then CSS, then JS)

Only return the JSON object, nothing else."""

        # Log the prompt
        log_entry = {
            "step": f"Execution Step {step_num + 1}",
            "step_description": current_step,
            "timestamp": datetime.now().isoformat(),
            "prompt": execution_prompt,
            "system_message": "You are an expert web developer who generates clean, modern, and functional code."
        }
        
        print("[PROMPT LOG]")
        print(f"   Step: {step_num + 1}/{len(state['plan'])}")
        print(f"   Prompt Length: {len(execution_prompt)} characters")
        print(f"   Context: {len(context)} characters\n")
        
        response = self.llm.invoke([
            SystemMessage(content="You are an expert web developer who generates clean, modern, and functional code."),
            HumanMessage(content=execution_prompt)
        ])
        
        # Parse response
        try:
            if hasattr(response, 'content'):
                response_text = response.content
            else:
                response_text = str(response)
            
            # Log the response
            log_entry["response"] = response_text
            log_entry["response_length"] = len(response_text)
            
            print("[LLM RESPONSE LOG]")
            print(f"   Response Length: {len(response_text)} characters")
            
            # Try to extract JSON from response
            # First, check if it's wrapped in markdown code blocks
            json_text = response_text.strip()
            if json_text.startswith('```'):
                # Extract content between code blocks
                lines = json_text.split('\n')
                # Remove first line (```json or ```)
                lines = lines[1:]
                # Find closing ```
                try:
                    end_idx = lines.index('```')
                    json_text = '\n'.join(lines[:end_idx])
                except ValueError:
                    # No closing ```, take everything after first line
                    json_text = '\n'.join(lines)
            
            result = json.loads(json_text)
            
            log_entry["parsed_result"] = {
                "html_generated": bool(result.get('html')),
                "css_generated": bool(result.get('css')),
                "js_generated": bool(result.get('js')),
                "explanation": result.get('explanation', '')
            }
            
            print(f"   HTML: {'[YES]' if result.get('html') else '[ NO]'} ({len(result.get('html', ''))} chars)")
            print(f"   CSS: {'[YES]' if result.get('css') else '[ NO]'} ({len(result.get('css', ''))} chars)")
            print(f"   JS: {'[YES]' if result.get('js') else '[ NO]'} ({len(result.get('js', ''))} chars)")
            
            # Ensure output directory exists
            output_dir = state.get('output_dir', 'generated_website')
            os.makedirs(output_dir, exist_ok=True)
            
            # Save files immediately as they are generated
            files_created_this_step = []
            
            # Update state with generated code and save HTML
            if result.get('html'):
                state['html_code'] = result['html']
                html_path = os.path.join(output_dir, 'index.html')
                with open(html_path, 'w', encoding='utf-8') as f:
                    f.write(result['html'])
                files_created_this_step.append(html_path)
                print(f"   [FILE] Saved: {html_path}")
            
            # Update state with generated code and save CSS
            if result.get('css'):
                state['css_code'] = result['css']
                css_path = os.path.join(output_dir, 'style.css')
                with open(css_path, 'w', encoding='utf-8') as f:
                    f.write(result['css'])
                files_created_this_step.append(css_path)
                print(f"   [FILE] Saved: {css_path}")
            
            # Update state with generated code and save JavaScript
            if result.get('js'):
                state['js_code'] = result['js']
                js_path = os.path.join(output_dir, 'script.js')
                with open(js_path, 'w', encoding='utf-8') as f:
                    f.write(result['js'])
                files_created_this_step.append(js_path)
                print(f"   [FILE] Saved: {js_path}")
            
            # Ensure HTML references CSS/JS files when they exist
            self._ensure_asset_links(
                state,
                output_dir,
                has_css=bool(result.get('css')),
                has_js=bool(result.get('js')),
            )
            
            # Track files created
            if 'files_created' not in state:
                state['files_created'] = []
            state['files_created'].extend(files_created_this_step)
            
            explanation = result.get('explanation', 'Code generated')
            print(f"\n   [OK] {explanation}")
            if files_created_this_step:
                print(f"   [FILES] Created {len(files_created_this_step)} file(s) in this step")
            
            state['completed_steps'].append({
                'step': current_step,
                'explanation': explanation,
                'files_created': files_created_this_step
            })
            
        except json.JSONDecodeError as e:
            print(f"   [WARN] Could not parse response, attempting fallback...")
            print(f"   [DEBUG] First 200 chars: {response_text[:200]}")
            log_entry["error"] = f"JSON parse error: {str(e)}"
            log_entry["fallback_used"] = True
            
            # Ensure output directory exists
            output_dir = state.get('output_dir', 'generated_website')
            os.makedirs(output_dir, exist_ok=True)
            
            files_created_this_step = []
            
            # Fallback: try to extract code blocks and save immediately
            if '```html' in response_text:
                html_start = response_text.find('```html') + 7
                html_end = response_text.find('```', html_start)
                state['html_code'] = response_text[html_start:html_end].strip()
                # Save HTML immediately
                html_path = os.path.join(output_dir, 'index.html')
                with open(html_path, 'w', encoding='utf-8') as f:
                    f.write(state['html_code'])
                files_created_this_step.append(html_path)
                print(f"   [FILE] Saved (fallback): {html_path}")
            
            if '```css' in response_text:
                css_start = response_text.find('```css') + 6
                css_end = response_text.find('```', css_start)
                state['css_code'] = response_text[css_start:css_end].strip()
                # Save CSS immediately
                css_path = os.path.join(output_dir, 'style.css')
                with open(css_path, 'w', encoding='utf-8') as f:
                    f.write(state['css_code'])
                files_created_this_step.append(css_path)
                print(f"   [FILE] Saved (fallback): {css_path}")
            
            if '```javascript' in response_text or '```js' in response_text:
                js_marker = '```javascript' if '```javascript' in response_text else '```js'
                js_start = response_text.find(js_marker) + len(js_marker)
                js_end = response_text.find('```', js_start)
                state['js_code'] = response_text[js_start:js_end].strip()
                # Save JS immediately
                js_path = os.path.join(output_dir, 'script.js')
                with open(js_path, 'w', encoding='utf-8') as f:
                    f.write(state['js_code'])
                files_created_this_step.append(js_path)
                print(f"   [FILE] Saved (fallback): {js_path}")
            
            # Ensure HTML references CSS/JS files when they exist (fallback path)
            self._ensure_asset_links(
                state,
                output_dir,
                has_css=bool(state.get('css_code')),
                has_js=bool(state.get('js_code')),
            )
            
            # Track files created
            if 'files_created' not in state:
                state['files_created'] = []
            state['files_created'].extend(files_created_this_step)
            
            state['completed_steps'].append({
                'step': current_step,
                'explanation': 'Code extracted using fallback method',
                'files_created': files_created_this_step
            })
        
        if 'logs' not in state:
            state['logs'] = []
        state['logs'].append(log_entry)
        
        state['current_step'] += 1
        return state
    
    def _ensure_asset_links(self, state: AgentState, output_dir: str, has_css: bool, has_js: bool) -> None:
        """Ensure that generated HTML links to CSS and JS files when they exist."""
        html_content = state.get('html_code', '')
        html_path = os.path.join(output_dir, 'index.html')
        
        # If state does not have HTML, try reading from disk
        if not html_content and os.path.exists(html_path):
            try:
                with open(html_path, 'r', encoding='utf-8') as f:
                    html_content = f.read()
            except OSError:
                return
        
        if not html_content:
            return
        
        updated = False
        
        # Ensure CSS link tag
        if has_css and 'style.css' not in html_content:
            link_tag = '<link rel="stylesheet" href="style.css">'
            if '</head>' in html_content:
                html_content = html_content.replace('</head>', f'    {link_tag}\n</head>')
            else:
                # No head tag, prepend at top
                html_content = link_tag + '\n' + html_content
            updated = True
        
        # Ensure JS script tag
        if has_js and 'script.js' not in html_content:
            script_tag = '<script src="script.js"></script>'
            if '</body>' in html_content:
                html_content = html_content.replace('</body>', f'    {script_tag}\n</body>')
            else:
                # No body tag, append at end
                html_content = html_content + '\n' + script_tag
            updated = True
        
        if updated:
            state['html_code'] = html_content
            try:
                with open(html_path, 'w', encoding='utf-8') as f:
                    f.write(html_content)
                print(f"   [LINK] Updated HTML to reference CSS/JS: {html_path}")
            except OSError:
                print("   [WARN] Failed to update index.html with CSS/JS links")
    
    def should_continue(self, state: AgentState) -> str:
        """Decide whether to continue executing steps or finalize"""
        if state['current_step'] >= len(state['plan']):
            return "finalize"
        return "continue"
    
    def finalize_node(self, state: AgentState) -> AgentState:
        """Finalize by confirming files and saving logs"""
        print("\n" + "="*60)
        print("[FINALIZING] Finalizing project...\n")
        
        output_dir = state.get('output_dir', 'generated_website')
        os.makedirs(output_dir, exist_ok=True)
        
        # Files should already be created during execution
        # Just verify and report them
        files_created = state.get('files_created', [])
        
        if not files_created:
            # Fallback: if somehow files weren't created, create them now
            print("   [WARN] No files were created during execution, creating them now...")
            
            if state.get('html_code'):
                html_path = os.path.join(output_dir, 'index.html')
                with open(html_path, 'w', encoding='utf-8') as f:
                    f.write(state['html_code'])
                files_created.append(html_path)
                print(f"   ✅ Created: {html_path}")
            
            if state.get('css_code'):
                css_path = os.path.join(output_dir, 'style.css')
                with open(css_path, 'w', encoding='utf-8') as f:
                    f.write(state['css_code'])
                files_created.append(css_path)
                print(f"   ✅ Created: {css_path}")
            
            if state.get('js_code'):
                js_path = os.path.join(output_dir, 'script.js')
                with open(js_path, 'w', encoding='utf-8') as f:
                    f.write(state['js_code'])
                files_created.append(js_path)
                print(f"   ✅ Created: {js_path}")
            
            state['files_created'] = files_created
        else:
            print(f"   [INFO] {len(files_created)} file(s) were created during execution:")
            for file in files_created:
                print(f"      - {file}")
        
        # Save logs if enabled
        if state.get('enable_logging', self.enable_logging) and state.get('logs'):
            log_path = os.path.join(output_dir, 'agent_logs.json')
            with open(log_path, 'w', encoding='utf-8') as f:
                json.dump({
                    'user_prompt': state['user_prompt'],
                    'plan': state['plan'],
                    'total_steps': len(state['plan']),
                    'logs': state['logs'],
                    'files_created': files_created,
                    'timestamp': datetime.now().isoformat()
                }, f, indent=2)
            print(f"   [LOG] Created: {log_path}")
            
            # Also create a human-readable log
            readable_log_path = os.path.join(output_dir, 'agent_logs.txt')
            with open(readable_log_path, 'w', encoding='utf-8') as f:
                f.write("="*80 + "\n")
                f.write("CODE GENERATOR AGENT - EXECUTION LOG\n")
                f.write("="*80 + "\n\n")
                f.write(f"User Prompt: {state['user_prompt']}\n")
                f.write(f"Timestamp: {datetime.now().isoformat()}\n")
                f.write(f"Model: {MODEL_NAME}\n")
                f.write(f"Total Steps: {len(state['plan'])}\n\n")
                
                f.write("="*80 + "\n")
                f.write("PLAN\n")
                f.write("="*80 + "\n")
                for i, step in enumerate(state['plan'], 1):
                    f.write(f"{i}. {step}\n")
                f.write("\n")
                
                for i, log in enumerate(state['logs'], 1):
                    f.write("="*80 + "\n")
                    f.write(f"LOG ENTRY {i}: {log.get('step', 'Unknown')}\n")
                    f.write("="*80 + "\n")
                    f.write(f"Timestamp: {log.get('timestamp', 'N/A')}\n")
                    if 'step_description' in log:
                        f.write(f"Step Description: {log['step_description']}\n")
                    f.write("\n--- PROMPT ---\n")
                    f.write(f"System Message: {log.get('system_message', 'N/A')}\n\n")
                    f.write(f"{log.get('prompt', 'N/A')}\n")
                    f.write("\n--- RESPONSE ---\n")
                    f.write(f"Length: {log.get('response_length', 0)} characters\n\n")
                    f.write(f"{log.get('response', 'N/A')}\n")
                    
                    if 'parsed_result' in log:
                        f.write("\n--- PARSED RESULT ---\n")
                        f.write(f"{json.dumps(log['parsed_result'], indent=2)}\n")
                    
                    if 'error' in log:
                        f.write(f"\n--- ERROR ---\n{log['error']}\n")
                    
                    f.write("\n\n")
                
                f.write("="*80 + "\n")
                f.write("FILES CREATED\n")
                f.write("="*80 + "\n")
                for file in files_created:
                    f.write(f"- {file}\n")
                
            print(f"   [LOG] Created: {readable_log_path}")
        
        print(f"\n[SUCCESS] Generated {len(files_created)} file(s) in '{output_dir}/'")
        print(f"\n[OPEN] {os.path.join(output_dir, 'index.html')} in your browser to view the result!")
        
        return state
    
    def run(self, user_prompt: str, output_dir: str = "generated_website") -> AgentState:
        """
        Run the agent with a user prompt
        
        Args:
            user_prompt: The user's request for what to build
            output_dir: Directory where files will be saved
            
        Returns:
            Final state with all generated code
        """
        initial_state = AgentState(
            user_prompt=user_prompt,
            plan=[],
            current_step=0,
            completed_steps=[],
            html_code="",
            css_code="",
            js_code="",
            files_created=[],
            output_dir=output_dir,
            logs=[],
            enable_logging=self.enable_logging
        )
        
        final_state = self.graph.invoke(initial_state)
        return final_state

