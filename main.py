import os
import sys
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown

# Fix Windows encoding issue with emojis
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

# Load environment variables (Make sure GOOGLE_API_KEY is set in .env)
load_dotenv()

from core.agent import ReActAgent
# Import basic tools so they are registered
import tools.basic_tools

console = Console()

def main():
    welcome_text = """
This agent implements:
 - **Day 1**: ReAct Loop (Thought -> Action -> Observation)
 - **Day 2**: Tools (Math, etc.)
 - **Day 3**: Progressive Disclosure & Agent Skills
 - **Day 4**: Human-in-the-loop & Safety Guardrails

Type 'exit' to quit.
"""
    console.print(Panel(Markdown(welcome_text), title="[bold green]🌾 Welcome to Kaggriculture_Agent (Mini-Antigravity)[/bold green]", border_style="green"))
    
    # Initialize the agent
    agent = ReActAgent(model_id="gemini-2.5-flash")
    
    while True:
        try:
            user_input = console.input("\n[bold blue]👤 You:[/bold blue] ")
            if user_input.lower() in ['exit', 'quit']:
                console.print("[bold red]Goodbye![/bold red]")
                break
                
            console.print("\n[bold cyan]🤖 Agent is thinking...[/bold cyan]")
            response = agent.run(user_input)
            
            console.print(Panel(response, title="[bold green]🤖 Kaggriculture_Agent Final Answer[/bold green]", border_style="green"))
            
        except KeyboardInterrupt:
            break
        except Exception as e:
            console.print(f"[bold red]Error:[/bold red] {e}")

if __name__ == "__main__":
    if not os.getenv("GOOGLE_API_KEY"):
        console.print("[bold red]Error:[/bold red] GOOGLE_API_KEY not found in environment variables.")
        console.print("Please create a .env file and add your GOOGLE_API_KEY.")
    else:
        main()
