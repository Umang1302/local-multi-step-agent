"""
Web interface for the Code Generator Agent
Run this to access the agent through a browser
"""

from flask import Flask, render_template, request, jsonify, send_from_directory, Response, stream_with_context
from flask_cors import CORS
import os
import sys
import json
import signal
import atexit
import queue
import threading
from datetime import datetime
from dotenv import load_dotenv

# Add current directory to path
sys.path.insert(0, os.path.dirname(__file__))

from agent import CodeGeneratorAgent, OLLAMA_HOST, MODEL_NAME

app = Flask(__name__)
CORS(app)

# Load environment variables
load_dotenv()

# Global flag for graceful shutdown
shutdown_flag = False

def cleanup():
    """Cleanup function called on exit"""
    global shutdown_flag
    if not shutdown_flag:
        shutdown_flag = True
        print("\n" + "="*60)
        print("Shutting down server...")
        print("Port will be freed momentarily")
        print("="*60 + "\n")

def signal_handler(signum, frame):
    """Handle shutdown signals"""
    print(f"\n[SIGNAL] Received signal {signum}")
    cleanup()
    sys.exit(0)

# Register cleanup handlers
atexit.register(cleanup)
signal.signal(signal.SIGINT, signal_handler)  # Ctrl+C
signal.signal(signal.SIGTERM, signal_handler)  # Termination signal

class WebAgentCallback:
    """Callback to capture agent progress for web display with streaming support"""
    def __init__(self, event_queue=None):
        self.events = []
        self.event_queue = event_queue  # For streaming events
    
    def add_event(self, event_type, data):
        """Add an event to the stream"""
        event = {
            'type': event_type,
            'timestamp': datetime.now().isoformat(),
            'data': data
        }
        self.events.append(event)
        
        # If queue exists, push event for streaming
        if self.event_queue:
            self.event_queue.put(event)
        
        return event

# Custom agent wrapper for web interface
class WebCodeGeneratorAgent(CodeGeneratorAgent):
    """Agent with web callbacks"""
    
    def __init__(self, callback, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.callback = callback
    
    def plan_node(self, state):
        """Planning node with web callback"""
        self.callback.add_event('node_start', {
            'node': 'plan_node',
            'message': '🤔 Starting Planning Node'
        })
        
        self.callback.add_event('thinking', {
            'message': 'Analyzing your request and creating a plan...'
        })
        
        # Get the planning prompt
        planning_prompt = f"""You are an expert web developer. Given the user's request, create a detailed step-by-step plan to build the requested website/component.

User Request: {state['user_prompt']}

Create a plan with 3-5 specific steps. Each step should be clear and actionable.
Format your response as a JSON list of strings, like this:
["Step 1: ...", "Step 2: ...", "Step 3: ..."]

Only return the JSON array, nothing else."""
        
        self.callback.add_event('prompt', {
            'step': 'Planning',
            'system_message': 'You are a helpful web development planning assistant.',
            'prompt': planning_prompt,
            'prompt_length': len(planning_prompt)
        })
        
        # Call parent implementation
        state = super().plan_node(state)
        
        # Send response log
        if state.get('logs'):
            last_log = state['logs'][-1]
            self.callback.add_event('response', {
                'step': 'Planning',
                'response': last_log.get('response', ''),
                'response_length': last_log.get('response_length', 0)
            })
        
        # Send plan to web
        self.callback.add_event('plan', {
            'plan': state['plan']
        })
        
        self.callback.add_event('node_complete', {
            'node': 'plan_node',
            'message': '✅ Planning Node Complete'
        })
        
        return state
    
    def show_plan_node(self, state):
        """Show plan node - display to user"""
        self.callback.add_event('node_start', {
            'node': 'show_plan_node',
            'message': '📋 Starting Show Plan Node'
        })
        
        self.callback.add_event('node_complete', {
            'node': 'show_plan_node',
            'message': '✅ Show Plan Node Complete'
        })
        
        return super().show_plan_node(state)
    
    def execute_step_node(self, state):
        """Execution node with web callback"""
        step_num = state['current_step']
        
        if step_num >= len(state['plan']):
            return state
        
        current_step = state['plan'][step_num]
        
        self.callback.add_event('node_start', {
            'node': 'execute_step_node',
            'message': f'⚙️ Starting Execute Step Node (Step {step_num + 1}/{len(state["plan"])})'
        })
        
        self.callback.add_event('step_start', {
            'step_num': step_num + 1,
            'total_steps': len(state['plan']),
            'step_description': current_step,
            'status': 'in_progress'
        })
        
        # Get the execution prompt before calling parent
        context = ""
        if state['completed_steps']:
            context = "Previously completed:\n"
            for completed in state['completed_steps']:
                context += f"- {completed['step']}\n"
        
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

For this step, generate or update the necessary code (HTML, CSS, or JavaScript).
Return your response in this JSON format:
{{
    "html": "full HTML code here or empty string if not needed",
    "css": "full CSS code here or empty string if not needed", 
    "js": "full JavaScript code here or empty string if not needed",
    "explanation": "Brief explanation of what you did"
}}

Important:
- Generate COMPLETE code, not snippets
- If a file was already generated, you can update it or leave it as is
- HTML should be a complete valid HTML5 document
- CSS should be complete styling
- JavaScript should be complete and functional

Only return the JSON object, nothing else."""
        
        # Send prompt to web
        self.callback.add_event('step_prompt', {
            'step_num': step_num + 1,
            'prompt': execution_prompt,
            'prompt_length': len(execution_prompt),
            'system_message': 'You are an expert web developer who generates clean, modern, and functional code.'
        })
        
        # Call parent implementation
        state = super().execute_step_node(state)
        
        # Send response to web
        if state.get('logs'):
            last_log = state['logs'][-1]
            self.callback.add_event('step_response', {
                'step_num': step_num + 1,
                'response': last_log.get('response', ''),
                'response_length': last_log.get('response_length', 0)
            })
            
            self.callback.add_event('step_complete', {
                'step_num': step_num + 1,
                'parsed_result': last_log.get('parsed_result', {}),
                'status': 'completed',
                'error': last_log.get('error', None)
            })
        
        self.callback.add_event('node_complete', {
            'node': 'execute_step_node',
            'message': f'✅ Execute Step Node Complete (Step {step_num + 1})'
        })
        
        return state
    
    def finalize_node(self, state):
        """Finalize node with web callback"""
        self.callback.add_event('node_start', {
            'node': 'finalize_node',
            'message': '💾 Starting Finalize Node'
        })
        
        self.callback.add_event('finalizing', {
            'message': 'Saving generated files...'
        })
        
        # Call parent implementation
        state = super().finalize_node(state)
        
        # Send completion
        self.callback.add_event('complete', {
            'files_created': state['files_created'],
            'output_dir': state['output_dir']
        })
        
        self.callback.add_event('node_complete', {
            'node': 'finalize_node',
            'message': '✅ Finalize Node Complete'
        })
        
        return state

@app.route('/')
def index():
    """Serve the main page"""
    print("[BACKEND] Main page requested")
    return render_template('index.html')

@app.route('/simple')
def simple_test():
    """Serve simple test page"""
    print("[BACKEND] Simple test page requested")
    return render_template('simple_test.html')

@app.route('/test')
def test_page():
    """Serve test page"""
    print("[BACKEND] Test page requested")
    return render_template('test.html')

@app.route('/api/config', methods=['GET'])
def get_config():
    """Get current configuration"""
    print("[BACKEND] Config requested")
    return jsonify({
        'ollama_host': OLLAMA_HOST,
        'model': MODEL_NAME
    })

@app.route('/api/generate-stream', methods=['POST'])
def generate_stream():
    """Generate code with real-time event streaming using SSE"""
    print("\n" + "="*70)
    print("[BACKEND] /api/generate-stream endpoint hit!")
    print("="*70)
    
    data = request.json
    user_prompt = data.get('prompt', '')
    output_dir = data.get('output_dir', 'web_generated')
    
    print(f"[BACKEND] Starting streaming generation...")
    print(f"[BACKEND] Prompt length: {len(user_prompt)}")
    
    if not user_prompt:
        return jsonify({'error': 'No prompt provided'}), 400
    
    def generate():
        """Generator function for SSE"""
        event_queue = queue.Queue()
        
        def run_agent():
            """Run agent in separate thread"""
            try:
                print("[BACKEND] Creating callback with queue...")
                callback = WebAgentCallback(event_queue=event_queue)
                
                print("[BACKEND] Creating agent...")
                agent = WebCodeGeneratorAgent(callback, enable_logging=True)
                
                print("[BACKEND] Running agent...")
                final_state = agent.run(user_prompt=user_prompt, output_dir=output_dir)
                
                # Send completion event
                event_queue.put({
                    'type': 'done',
                    'data': {
                        'files': final_state.get('files_created', []),
                        'output_dir': output_dir
                    }
                })
                
                print(f"[BACKEND] Agent completed, sent {len(callback.events)} events")
                
            except Exception as e:
                print(f"[BACKEND] Error in agent: {str(e)}")
                import traceback
                traceback.print_exc()
                event_queue.put({
                    'type': 'error',
                    'data': {'error': str(e)}
                })
        
        # Start agent in background thread
        agent_thread = threading.Thread(target=run_agent)
        agent_thread.daemon = True
        agent_thread.start()
        
        # Stream events as they come
        while True:
            try:
                # Wait for event with timeout
                event = event_queue.get(timeout=0.5)
                
                # Send event as SSE
                yield f"data: {json.dumps(event)}\n\n"
                
                # If done or error, stop streaming
                if event['type'] in ['done', 'error']:
                    print(f"[BACKEND] Streaming complete: {event['type']}")
                    break
                    
            except queue.Empty:
                # Send heartbeat to keep connection alive
                yield f": heartbeat\n\n"
                
                # Check if thread is still alive
                if not agent_thread.is_alive():
                    # Thread died unexpectedly
                    yield f"data: {json.dumps({'type': 'error', 'data': {'error': 'Agent thread died unexpectedly'}})}\n\n"
                    break
    
    return Response(
        stream_with_context(generate()),
        mimetype='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'X-Accel-Buffering': 'no',
            'Connection': 'keep-alive'
        }
    )

@app.route('/api/generate', methods=['POST'])
def generate():
    """Generate code based on user prompt (non-streaming version for fallback)"""
    print("\n" + "="*70)
    print("[BACKEND] /api/generate endpoint hit!")
    print("="*70)
    
    try:
        print("[BACKEND] Parsing request data...")
        data = request.json
        print(f"[BACKEND] Request data received: {bool(data)}")
        
        user_prompt = data.get('prompt', '')
        output_dir = data.get('output_dir', 'web_generated')
        
        print(f"[BACKEND] Prompt length: {len(user_prompt)}")
        print(f"[BACKEND] Output dir: {output_dir}")
        
        if not user_prompt:
            print("[BACKEND] ERROR: No prompt provided")
            return jsonify({'success': False, 'error': 'No prompt provided'}), 400
        
        # Create callback
        print("[BACKEND] Creating WebAgentCallback...")
        callback = WebAgentCallback()
        print(f"[BACKEND] Callback created, initial events: {len(callback.events)}")
        
        # Create agent with callback
        print("[BACKEND] Creating WebCodeGeneratorAgent...")
        agent = WebCodeGeneratorAgent(callback, enable_logging=True)
        print(f"[BACKEND] Agent created")
        
        # Run agent
        print(f"[BACKEND] Starting agent.run()...")
        final_state = agent.run(user_prompt=user_prompt, output_dir=output_dir)
        
        print(f"[BACKEND] Agent.run() completed!")
        print(f"[BACKEND] Events captured by callback: {len(callback.events)}")
        print(f"[BACKEND] Event types: {[e['type'] for e in callback.events]}")
        print(f"[BACKEND] Files created: {final_state.get('files_created', [])}")
        
        response_data = {
            'success': True,
            'events': callback.events,
            'files': final_state.get('files_created', []),
            'output_dir': output_dir
        }
        
        print(f"[BACKEND] Preparing response with {len(callback.events)} events")
        print(f"[BACKEND] Response data keys: {list(response_data.keys())}")
        print("="*70 + "\n")
        
        return jsonify(response_data)
        
    except Exception as e:
        print(f"[BACKEND] EXCEPTION occurred!")
        print(f"[BACKEND] Error type: {type(e).__name__}")
        print(f"[BACKEND] Error message: {str(e)}")
        import traceback
        print("[BACKEND] Full traceback:")
        traceback.print_exc()
        print("="*70 + "\n")
        
        return jsonify({
            'success': False,
            'error': f"{type(e).__name__}: {str(e)}"
        }), 500

@app.route('/api/view/<path:filename>')
def view_file(filename):
    """View generated files"""
    try:
        # Get the directory from query parameter
        output_dir = request.args.get('dir', 'web_generated')
        file_path = os.path.join(output_dir, filename)
        
        if not os.path.exists(file_path):
            return jsonify({'error': 'File not found'}), 404
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return jsonify({
            'filename': filename,
            'content': content
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/preview/<path:filename>')
def preview(filename):
    """Preview generated HTML"""
    output_dir = request.args.get('dir', 'web_generated')
    return send_from_directory(output_dir, filename)

if __name__ == '__main__':
    try:
        print("\n" + "="*60)
        print("CODE GENERATOR AGENT - WEB INTERFACE")
        print("="*60)
        print(f"Ollama Host: {OLLAMA_HOST}")
        print(f"Model: {MODEL_NAME}")
        print("\nStarting server...")
        print("Open your browser and go to: http://localhost:5001")
        print("\nPress Ctrl+C to stop the server")
        print("="*60 + "\n")
        
        app.run(debug=False, host='0.0.0.0', port=5001, use_reloader=False)
    
    except KeyboardInterrupt:
        print("\n[INTERRUPT] Keyboard interrupt received")
        cleanup()
    
    except Exception as e:
        print(f"\n[ERROR] Server error: {str(e)}")
        cleanup()
    
    finally:
        print("[EXIT] Server stopped")
        # Force cleanup
        cleanup()

