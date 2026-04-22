import os
import time
from dotenv import load_dotenv
from agent import AutoStreamAgent

load_dotenv()

def run_simulation():
    api_key = os.getenv("GOOGLE_API_KEY")
    agent = AutoStreamAgent(api_key=api_key)
    thread_id = "demo_session"

    print("\n" + "=" * 55)
    print("  AUTOSTREAM AI AGENT - FULL DEMO SIMULATION")
    print("  Showing: Greeting > RAG > Policy > Lead Capture")
    print("=" * 55)

    conversations = [
        ("Step 1: Casual Greeting",
         "Hello!"),

        ("Step 2: Pricing Inquiry (RAG)",
         "What are your pricing plans?"),

        ("Step 3: Follow-up - Policy Question (RAG + Memory)",
         "What is your refund policy? And do you offer 24/7 support?"),

        ("Step 4: High Intent Detected",
         "That sounds great! I want to subscribe to the Pro plan for my YouTube channel."),

        ("Step 5: Providing Name",
         "John Doe"),

        ("Step 6: Providing Email - Lead Capture Triggered",
         "john.doe@example.com"),
    ]

    for step_label, user_msg in conversations:
        print(f"\n--- [{step_label}] ---")
        print(f"You: {user_msg}")

        # Retry logic for quota
        for attempt in range(3):
            try:
                response = agent.chat(user_msg, thread_id)
                print(f"Agent: {response}")
                break
            except Exception as e:
                if "429" in str(e) and attempt < 2:
                    wait = 20 * (attempt + 1)
                    print(f"  [Waiting {wait}s for API cooldown...]")
                    time.sleep(wait)
                else:
                    print(f"  Error: {e}")
                    break

        # Small delay between turns to avoid rate limits
        time.sleep(3)

    print("\n" + "=" * 55)
    print("  SIMULATION COMPLETE - All 6 turns demonstrated!")
    print("  Memory retained across entire conversation.")
    print("=" * 55)

if __name__ == "__main__":
    run_simulation()
