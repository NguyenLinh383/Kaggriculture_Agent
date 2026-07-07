from core.agent import ReActAgent
import json
import sys

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

agent = ReActAgent()

print("Testing direct agent.run with mocked Gradio chat_context...")

chat_history = [
    {"role": "user", "content": [{"text": "Hello", "type": "text"}]},
    {"role": "assistant", "content": [{"text": "Hi there", "type": "text"}]}
]

try:
    final_answer = agent.run("What crop?", chat_context=chat_history)
    print("SUCCESS!")
    print(final_answer)
except Exception as e:
    print(f"CRASHED: {e}")
