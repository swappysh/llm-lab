from dataclasses import dataclass
import logging


@dataclass
class GameConfig:
    MAX_HINT_TOKENS: int = 50
    MAX_PHILOSOPHY_TOKENS: int = 150
    MAX_HINT_WORDS: int = 10
    MODEL_NAME: str = "gpt-5-nano"
    MEMORY_LOOKBACK: int = 10
    
    # Scoring
    MAX_SCORE: int = 10
    SUCCESS_WEIGHT: float = 10.0
    LENGTH_PENALTY: float = 1.0
    ANSWER_WORD_PENALTY: float = 20.0
    OVER_LIMIT_PENALTY_MULTIPLIER: float = 0.5
    SUCCESS_SIMILARITY_THRESHOLD: float = 0.7
    
    # Logging
    LOGGING_CONFIG_FILE: str = "logging_config.yaml"
    
    # File paths
    DEFAULT_DATASET: str = 'dataset.txt'