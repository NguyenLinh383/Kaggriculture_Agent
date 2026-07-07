from gradio_client import Client
import time
import sys

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

try:
    print("Connecting to local Gradio server...")
    client = Client("http://127.0.0.1:7860/")
    
    print("Sending message 1: 'My soil is clay and 5 acres. Please purchase 50kg of fertilizer for it.'")
    history = []
    
    # In Gradio 6.x, the respond API might just take inputs and return outputs.
    # Let's inspect the API using client.view_api()
    # Actually, we can just call client.predict
    
    result = client.predict(
        message="My soil is clay and 5 acres. Please purchase 50kg of fertilizer for it.",
        chat_history=history,
        auto_approve=False,
        api_name="/respond"
    )
    
    print("----- RESPONSE 1 -----")
    print(result)
    
    print("\nSending message 2 (Context Check): 'It is for wheat'")
    
    # Update history with the result
    history = result[1] # The second element is the updated chat_history
    
    result2 = client.predict(
        message="It is for wheat",
        chat_history=history,
        auto_approve=True,
        api_name="/respond"
    )
    
    print("----- RESPONSE 2 -----")
    print(result2)
    
    print("TEST PASSED")
except Exception as e:
    print(f"TEST FAILED: {e}")
