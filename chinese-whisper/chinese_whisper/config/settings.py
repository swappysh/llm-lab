from dataclasses import dataclass


@dataclass
class GameConfig:
    MAX_HINT_TOKENS: int = 50
    MAX_PHILOSOPHY_TOKENS: int = 150
    MAX_HINT_WORDS: int = 10
    MODEL_NAME: str = "gpt-5-nano"
    MEMORY_LOOKBACK: int = 10
    
    # Scoring
    MAX_SCORE: int = 10
    
    # File paths
    DEFAULT_DATASET: str = 'dataset.txt'