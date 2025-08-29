from typing import Dict, List
from openai import OpenAI


class Agent:
    def __init__(self, name: str, client: OpenAI):
        self.name = name
        self.client = client
        self.philosophy = ""
        self.memory = []
        self.scratch_pad = ""
    
    def update_philosophy(self, experience: str):
        self.philosophy += f"\n{experience}"
    
    def add_memory(self, interaction: Dict):
        self.memory.append(interaction)