"""
Healthcare Operations Assistant - Command Line Interface
"""
import sys
import os
import src.infrastructure.settings as settings
from src.workflow.engine_builder import initialize_engine
from dotenv import load_dotenv

load_dotenv()

def main():
    print("=== Healthcare Operations Assistant ===")
    print("Type 'exit' or 'quit' to end session.")
    
    provider = input("Select provider (huggingface/gemini) [default: huggingface]: ").strip().lower() or "huggingface"
    
    if provider == "huggingface":
        access_key = settings.HF_ACCESS_KEY
    else:
        access_key = os.environ.get("GOOGLE_API_KEY")
    
    if not access_key:
        print(f"Error: Missing API key for {provider}")
        sys.exit(1)

    simulation = input("Enable simulation mode? (yes/no) [default: no]: ").strip().lower()
    settings.SIMULATION_MODE = simulation == "yes"

    try:
        engine = initialize_engine(provider, access_key)
        print(f"\nEngine initialized with {provider}. Ready for queries.\n")
    except Exception as e:
        print(f"Failed to initialize engine: {e}")
        sys.exit(1)

    while True:
        try:
            query = input("\nYou: ").strip()
            if query.lower() in ["exit", "quit"]:
                break
            
            response = engine.invoke({"input": query})
            print("\nAssistant:", response['output'])
            
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Error: {e}")

    print("\nSession ended.")

if __name__ == "__main__":
    main()
