import unittest
import os
from dotenv import load_dotenv

# Ensure environment is loaded for testing
load_dotenv()

from core.agent import ReActAgent
from core.tools import registry
import tools.basic_tools

class TestKaggricultureAgent(unittest.TestCase):
    def setUp(self):
        self.agent = ReActAgent(model_id="gemini-2.5-flash")

    def test_tool_registration(self):
        """Test if core tools are registered correctly."""
        schemas = registry.get_tool_schemas()
        tool_names = [schema["name"] for schema in schemas]
        self.assertIn("load_skill", tool_names)
        self.assertIn("add_numbers", tool_names)
        
    def test_human_in_the_loop_flag(self):
        """Test if the security flag for sensitive tools is working."""
        # Force load the skill for testing
        self.agent.load_skill("agriculture_expert")
        
        self.assertTrue(registry.requires_approval("purchase_fertilizer"), 
                        "purchase_fertilizer MUST require approval!")
        self.assertFalse(registry.requires_approval("analyze_soil"), 
                         "analyze_soil should NOT require approval.")

if __name__ == '__main__':
    unittest.main()
