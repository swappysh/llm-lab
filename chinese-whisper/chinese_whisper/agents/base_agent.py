from typing import Dict, List
from openai import OpenAI
from ..config.settings import GameConfig


class Agent:
    def __init__(self, name: str, client: OpenAI, memory_limit: int = None):
        self.name = name
        self.client = client
        self.philosophy = ""
        self.memory = []
        self.scratch_pad = ""
        self.memory_limit = memory_limit or GameConfig.MEMORY_LOOKBACK
    
    def update_philosophy(self, experience: str):
        self.philosophy += f"\n{experience}"
    
    def add_memory(self, interaction: Dict):
        self.memory.append(interaction)
        self._cleanup_memory()
    
    def _cleanup_memory(self):
        """Keep only the most recent memories up to the memory limit"""
        if len(self.memory) > self.memory_limit:
            # Keep only the most recent memories
            self.memory = self.memory[-self.memory_limit:]
    
    def get_recent_memories(self, count: int = None) -> List[Dict]:
        """Get the most recent memories, up to the specified count"""
        count = count or self.memory_limit
        return self.memory[-count:] if count else self.memory
    
    def clear_memory(self):
        """Clear all memories - useful for resetting agent state"""
        self.memory = []