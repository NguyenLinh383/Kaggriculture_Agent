import gradio as gr
import os
import sys
from dotenv import load_dotenv

# Fix Windows encoding issue with emojis if needed
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

load_dotenv()

from core.agent import ReActAgent
import tools.basic_tools

# Initialize the agent
agent = ReActAgent(model_id="gemini-2.5-flash")

def chat_with_agent(message, history, auto_approve):
    """
    Function to handle Gradio chat requests.
    """
    full_trace = []
    
    def ui_callback(text):
        full_trace.append(text)
        
    # Run the agent with the callback to capture thoughts and actions
    # auto_approve is True if checkbox is checked, False otherwise
    try:
        final_answer = agent.run(message, output_callback=ui_callback, auto_approve=auto_approve, chat_context=history)
    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        ui_callback(f"**❌ SYSTEM CRASH:** {str(e)}\n```python\n{error_details}\n```")
    
    # Combine the trace into a single markdown string
    response_markdown = "\n\n".join(full_trace)
    if not response_markdown.strip() and final_answer:
        response_markdown = final_answer
    elif final_answer and f"**✅ Final Answer:** {final_answer}" not in response_markdown:
        # Just in case the final answer wasn't captured in the trace (e.g. errors or max steps)
        response_markdown += f"\n\n**🛑 System Message:** {final_answer}"
        
    print(f"DEBUG: full_trace = {full_trace}")
    print(f"DEBUG: response_markdown = {response_markdown}")
    return response_markdown

# Build the Gradio UI using Blocks
with gr.Blocks(title="Kaggriculture Agent") as demo:
    gr.Markdown(
        """
        # 🌾 Kaggriculture Agent (Web UI)
        Welcome to the **Capstone Project** submission for Track 1: Agents for Good.
        This agent implements ReAct, Progressive Disclosure, and a Security Gate.
        """
    )
    
    with gr.Row():
        with gr.Column(scale=4):
            chatbot = gr.Chatbot(height=500, label="Agent Reasoning & Chat")
            msg = gr.Textbox(label="Your Request", placeholder="E.g., My soil is clay and 5 acres. I need 50kg of fertilizer.")
            clear = gr.ClearButton([msg, chatbot])
            
        with gr.Column(scale=1):
            gr.Markdown("### 🛡️ Security Settings")
            gr.Markdown("The tool `purchase_fertilizer` requires human approval. Use this toggle to simulate the Human-in-the-loop decision.")
            auto_approve_toggle = gr.Checkbox(label="Approve Sensitive Actions", value=False)
            
    def respond(message, chat_history, auto_approve):
        bot_message = chat_with_agent(message, chat_history, auto_approve)
        chat_history.append({"role": "user", "content": message})
        chat_history.append({"role": "assistant", "content": bot_message})
        return "", chat_history

    msg.submit(respond, [msg, chatbot, auto_approve_toggle], [msg, chatbot])

if __name__ == "__main__":
    if not os.getenv("GOOGLE_API_KEY"):
        print("Error: GOOGLE_API_KEY not found in environment variables.")
    else:
        print("Starting Gradio Web Server...")
        demo.launch(server_name="127.0.0.1", server_port=7860, theme=gr.themes.Soft())
