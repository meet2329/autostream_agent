import os
import sys
import time
from dotenv import load_dotenv
from agent import AutoStreamAgent

load_dotenv()

def main():
    print("=" * 50)
    print("  AutoStream - AI Sales Agent")
    print("  Automated Video Editing for Content Creators")
    print("=" * 50)
    print("Type anything to chat. Type 'exit' to quit.\n")

    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        api_key = input("Enter your Google API Key: ").strip()
        if not api_key:
            print("API Key is required.")
            sys.exit(1)

    try:
        agent = AutoStreamAgent(api_key=api_key)
    except Exception as e:
        print(f"Failed to start agent: {e}")
        sys.exit(1)

    thread_id = "user_session_001"

    while True:
        try:
            user_input = input("You: ").strip()
            if not user_input:
                continue
            if user_input.lower() in ["exit", "quit"]:
                print("Thank you for visiting AutoStream! Goodbye.")
                break

            # Try with retry for quota errors
            for attempt in range(3):
                try:
                    response = agent.chat(user_input, thread_id)
                    print(f"Agent: {response}\n")
                    break
                except Exception as e:
                    if "429" in str(e) and attempt < 2:
                        wait = 15 * (attempt + 1)
                        print(f"[Please wait {wait}s - API cooling down...]")
                        time.sleep(wait)
                    else:
                        print(f"Error: {e}\n")
                        break

        except KeyboardInterrupt:
            print("\nGoodbye!")
            break

if __name__ == "__main__":
    main()
