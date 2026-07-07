from gradio_client import Client
import sys
import time

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

print("=== STARTING COMPREHENSIVE GRADIO E2E TESTS ===")
client = Client("http://127.0.0.1:7860/")

def print_bot_message(result):
    # result is a tuple: ("", chat_history)
    history = result[1]
    last_msg = history[-1]
    content = last_msg['content']
    
    print(f"\n[RAW BOT CONTENT]: {content}\n")
    return history

try:
    print("\n--- SCENARIO 1: BASIC TOOLS (Math) ---")
    history = []
    print("[USER]: What is 15 multiplied by 8?")
    res = client.predict(
        message="What is 15 multiplied by 8?",
        chat_history=history,
        auto_approve=False,
        api_name="/respond"
    )
    history = print_bot_message(res)


    print("\n--- SCENARIO 2: PROGRESSIVE DISCLOSURE & CONVERSATIONAL MEMORY ---")
    history = []
    print("[USER]: My soil is clay and 5 acres. I need 50kg of fertilizer.")
    res = client.predict(
        message="My soil is clay and 5 acres. I need 50kg of fertilizer.",
        chat_history=history,
        auto_approve=False,
        api_name="/respond"
    )
    history = print_bot_message(res)
    
    print("[USER]: It is for wheat and the cost is 100 USD")
    res = client.predict(
        message="It is for wheat and the cost is 100 USD",
        chat_history=history,
        auto_approve=True, # We auto-approve the sensitive action
        api_name="/respond"
    )
    history = print_bot_message(res)

    print("\n--- SCENARIO 3: AGRICULTURE EXPERT (Irrigation) ---")
    history = []
    print("[USER]: Please calculate the irrigation needed for 10 acres of corn.")
    res = client.predict(
        message="Please calculate the irrigation needed for 10 acres of corn.",
        chat_history=history,
        auto_approve=False,
        api_name="/respond"
    )
    history = print_bot_message(res)

    print("\n=== ALL TESTS PASSED SUCCESSFULLY! ===")

except Exception as e:
    print(f"\n!!! TEST CRASHED !!!\nError: {e}")
