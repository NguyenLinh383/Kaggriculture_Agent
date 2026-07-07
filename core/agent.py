import json
import os
from typing import List, Dict, Any
from google import genai
from google.genai import types

from core.tools import registry
from core.adk import skill_manager

# Note: Requires GOOGLE_API_KEY environment variable

SYSTEM_PROMPT = """You are a smart AI Agent.
You operate in a ReAct loop: Thought -> Action -> Observation -> ... -> Final Answer.
You have access to basic tools, and can load specialized skills on demand.

To execute a tool, your output MUST be a valid JSON object in this exact format:
{
  "thought": "Your reasoning here",
  "action": "tool_name",
  "action_input": {"param1": "value1"}
}

To provide the final answer, output a JSON object:
{
  "thought": "I have all the information needed.",
  "action": "final_answer",
  "action_input": {"answer": "Your final answer to the user."}
}

To load a specialized skill into your context, use the `load_skill` tool.

Here are the specialized skills you can load if needed (Progressive Disclosure):
{skill_metadata}
"""

class ReActAgent:
    def __init__(self, model_id: str = "gemini-2.5-flash"):
        self.client = genai.Client()
        self.model_id = model_id
        
        # Load the adk tools automatically
        registry.register(self.load_skill)
        
    def load_skill(self, skill_name: str) -> str:
        """Loads a specialized skill into the agent's context."""
        success = skill_manager.load_skill(skill_name)
        if success:
            return f"Successfully loaded skill '{skill_name}'. New tools are now available in your context."
        return f"Failed to load skill '{skill_name}'. It might not exist."

    def run(self, prompt: str, output_callback=None, auto_approve=None, chat_context=None) -> str:
        """Executes the ReAct loop until a final answer is reached or max steps exceeded.
        
        Args:
            prompt: The user query
            output_callback: Function to call with intermediate steps (thought, action) for Web UI
            auto_approve: If not None, bypasses input() and automatically approves (True) or denies (False)
            chat_context: Optional list of previous chat messages (dicts with 'role' and 'content')
        """
        
        history: List[types.Content] = []
        user_prompt = ""
        
        if chat_context:
            user_prompt += "--- Previous Conversation ---\n"
            for msg in chat_context:
                role = msg.get("role", "unknown")
                raw_content = msg.get("content", "")
                
                # Gradio 6.x might pass content as a string or a list of dicts
                content_str = ""
                if isinstance(raw_content, str):
                    content_str = raw_content
                elif isinstance(raw_content, list) and len(raw_content) > 0 and isinstance(raw_content[0], dict):
                    content_str = raw_content[0].get("text", "")
                
                # Extract only final answers from previous agent messages
                if "✅ Final Answer:" in content_str:
                    content_str = content_str.split("✅ Final Answer:")[-1].strip()
                    
                user_prompt += f"{role.capitalize()}: {content_str}\n"
            user_prompt += "---------------------------\n\n"
            
        user_prompt += f"Current User Request: {prompt}"
        
        history.append(types.Content(role="user", parts=[types.Part.from_text(text=user_prompt)]))
        
        max_steps = 10
        for step in range(max_steps):
            # 1. Build current system prompt with updated tools
            tool_schemas = registry.get_tool_schemas()
            sys_prompt = SYSTEM_PROMPT.replace("{skill_metadata}", skill_manager.get_skill_metadata())
            sys_prompt += "\n\nAvailable Tools:\n" + json.dumps(tool_schemas, indent=2)
            
            # 2. Call LLM
            try:
                response = self.client.models.generate_content(
                    model=self.model_id,
                    contents=history,
                    config=types.GenerateContentConfig(
                        system_instruction=sys_prompt,
                        temperature=0.2,
                        response_mime_type="application/json"
                    )
                )
                
                response_text = response.text
                history.append(types.Content(role="model", parts=[types.Part.from_text(text=response_text)]))
                
                # 3. Parse LLM action
                try:
                    action_data = json.loads(response_text)
                    thought = action_data.get("thought", "")
                    action = action_data.get("action", "")
                    action_input = action_data.get("action_input", {})
                    
                    from rich.console import Console
                    from rich.panel import Panel
                    console = Console()
                    
                    console.print(Panel(f"[italic cyan]{thought}[/italic cyan]", title="[bold magenta]💭 Thought[/bold magenta]", border_style="magenta"))
                    if output_callback:
                        output_callback(f"**💭 Thought:** {thought}")
                    
                    if action == "final_answer":
                        answer = action_input.get('answer', '')
                        if output_callback:
                            output_callback(f"**✅ Final Answer:** {answer}")
                        return answer
                    
                    action_str = f"**⚙️ Action:** `{action}` with `{action_input}`"
                    console.print(f"[bold yellow]⚙️ Action:[/bold yellow] [green]{action}[/green] with [white]{action_input}[/white]")
                    if output_callback:
                        output_callback(action_str)
                    
                    # Human-in-the-loop approval
                    if registry.requires_approval(action):
                        warning_msg = f"**⚠️ WARNING:** The tool `{action}` requires human approval! (Parameters: {action_input})"
                        console.print(Panel.fit(f"[bold red]⚠️ WARNING:[/bold red] The tool [white]'{action}'[/white] requires human approval!\nParameters: {action_input}", title="[bold red]Security Gate[/bold red]", border_style="red"))
                        if output_callback:
                            output_callback(warning_msg)
                            
                        if auto_approve is not None:
                            user_choice = 'y' if auto_approve else 'n'
                            console.print(f"[Web UI Auto-Decision]: {'Approved' if auto_approve else 'Denied'}")
                        else:
                            user_choice = input("Do you approve this action? (y/n): ")
                            
                        if user_choice.lower() != 'y':
                            observation = "Action denied by user. Do not attempt this action again."
                            console.print(f"[bold red]❌ Observation:[/bold red] {observation}")
                            if output_callback:
                                output_callback(f"**❌ Observation:** {observation}")
                            history.append(types.Content(
                                role="user", 
                                parts=[types.Part.from_text(text=f"Observation: {observation}")]
                            ))
                            continue
                    
                    # 4. Execute tool
                    observation = registry.execute(action, action_input)
                    console.print(f"[bold blue]🔍 Observation:[/bold blue] {observation}")
                    if output_callback:
                        output_callback(f"**🔍 Observation:** {observation}")
                    
                    history.append(types.Content(
                        role="user", 
                        parts=[types.Part.from_text(text=f"Observation: {observation}")]
                    ))
                    
                except json.JSONDecodeError:
                    error_msg = "Error: Invalid JSON format returned by the model."
                    print(f"[System] {error_msg}")
                    history.append(types.Content(role="user", parts=[types.Part.from_text(text=error_msg)]))
                    
            except Exception as e:
                return f"Agent encountered an error: {str(e)}"
                
        return "Agent stopped: Reached maximum steps."
