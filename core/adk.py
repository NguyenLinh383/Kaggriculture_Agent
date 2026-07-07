import os
import json
import importlib.util
from typing import Dict, Any, List
from core.tools import registry

class SkillManager:
    """
    Agent Development Kit (ADK) - Skill Manager
    Implements Progressive Disclosure by scanning SKILL.md files 
    and dynamically loading python files only when needed.
    """
    
    def __init__(self, skills_dir: str = "skills"):
        self.skills_dir = skills_dir
        self.available_skills: Dict[str, Dict[str, Any]] = {}
        self._scan_skills()
        
    def _scan_skills(self):
        """Scans the skills directory for SKILL.md files and registers their metadata."""
        if not os.path.exists(self.skills_dir):
            return
            
        for skill_name in os.listdir(self.skills_dir):
            skill_path = os.path.join(self.skills_dir, skill_name)
            if not os.path.isdir(skill_path):
                continue
                
            skill_md_path = os.path.join(skill_path, "SKILL.md")
            if os.path.exists(skill_md_path):
                # In a real app, parse Markdown. For simplicity, we assume JSON-like frontmatter or we just read lines.
                # Here we expect the first few lines to contain Name and Description.
                with open(skill_md_path, "r", encoding="utf-8") as f:
                    content = f.read()
                    
                self.available_skills[skill_name] = {
                    "name": skill_name,
                    "description": content[:200] + "...", # Simplified extraction
                    "path": skill_path,
                    "loaded": False
                }
                
    def get_skill_metadata(self) -> str:
        """Returns lightweight metadata for the system prompt to prevent context rot."""
        if not self.available_skills:
            return "No specialized skills available."
            
        lines = ["Available Specialized Skills (Load on demand):"]
        for skill_name, info in self.available_skills.items():
            lines.append(f"- {skill_name}: {info['description'][:100].replace(chr(10), ' ')}")
        return "\n".join(lines)
        
    def load_skill(self, skill_name: str) -> bool:
        """Dynamically loads the tools from a skill's actions.py file."""
        if skill_name not in self.available_skills:
            return False
            
        skill_info = self.available_skills[skill_name]
        if skill_info["loaded"]:
            return True # Already loaded
            
        actions_path = os.path.join(skill_info["path"], "actions.py")
        if not os.path.exists(actions_path):
            return False
            
        try:
            spec = importlib.util.spec_from_file_location(f"skills.{skill_name}.actions", actions_path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            skill_info["loaded"] = True
            return True
        except Exception as e:
            print(f"Error loading skill {skill_name}: {e}")
            return False

# Global skill manager instance
skill_manager = SkillManager()
