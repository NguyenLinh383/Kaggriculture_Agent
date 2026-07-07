import sys
import unittest
from unittest.mock import patch
import os
from dotenv import load_dotenv

# Fix Windows encoding issue with emojis
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

load_dotenv()

from core.agent import ReActAgent
import tools.basic_tools

class TestFullFlow(unittest.TestCase):
    @patch('builtins.input', return_value='y')
    def test_full_agent_flow(self, mock_input):
        print("\n--- STARTING FULL FLOW TEST ---")
        agent = ReActAgent()
        
        # Query that should trigger skill loading and then fertilizer purchase
        query = "My soil is clay and 5 acres. Please purchase 50 kg of fertilizer for it."
        
        print(f"Testing Query: {query}")
        response = agent.run(query)
        
        print(f"\nFinal Response: {response}")
        self.assertIsNotNone(response)
        self.assertNotEqual(response, "Agent stopped: Reached maximum steps.")
        print("--- FULL FLOW TEST PASSED ---\n")

if __name__ == '__main__':
    unittest.main()
