"""
Main script to run the Code Generator Agent
"""

import os
import sys
from dotenv import load_dotenv
from agent import CodeGeneratorAgent, OLLAMA_HOST, MODEL_NAME


def main():
    """Main function to run the code generator agent"""
    
    # Load environment variables
    load_dotenv()
    
    print("\n" + "="*60)
    print("CODE GENERATOR AGENT")
    print("   Powered by LangChain & LangGraph")
    print(f"   Using Ollama at {OLLAMA_HOST}")
    print(f"   Model: {MODEL_NAME}")
    print("="*60)
    
    # Get user prompt
    print("\nWhat would you like to build?")
    print("   (Describe a website, web app, or component)\n")
    user_prompt = input("Your prompt: ").strip()
    
    if not user_prompt:
        print("[ERROR] No prompt provided. Exiting...")
        sys.exit(1)
    
    # Get output directory
    print("\nWhere should I save the generated files?")
    output_dir = input("   Output directory (default: generated_website): ").strip()
    
    if not output_dir:
        output_dir = "generated_website"
    
    print("\n" + "="*60)
    
    # Initialize agent
    try:
        agent = CodeGeneratorAgent()
        
        # Run agent
        final_state = agent.run(user_prompt=user_prompt, output_dir=output_dir)
        
        print("\n" + "="*60)
        print("✨ All done! Your files are ready.")
        print("="*60)
        
    except Exception as e:
        print(f"\n[ERROR] Error: {str(e)}")
        print("\nTroubleshooting:")
        print("  1. Make sure Ollama is running (ollama serve)")
        print("  2. Check that the model is available (ollama list)")
        print(f"  3. Pull the model if needed (ollama pull {MODEL_NAME})")
        print("  4. Ensure you have installed all dependencies (pip install -r requirements.txt)")
        sys.exit(1)


if __name__ == "__main__":
    main()

