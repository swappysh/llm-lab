import logging
import logging.config
import yaml
import os
from pathlib import Path

def setup_logging():
    """Setup logging configuration from YAML file"""
    config_path = Path(__file__).parent.parent.parent / "logging_config.yaml"
    
    if config_path.exists():
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        logging.config.dictConfig(config)
    else:
        # Fallback to basic config
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.StreamHandler(),
                logging.FileHandler('chinese_whisper.log')
            ]
        )

def get_logger(name: str) -> logging.Logger:
    """Get a logger with the specified name"""
    return logging.getLogger(name)

def log_prompt(logger: logging.Logger, agent_name: str, prompt: str, response: str = None, reasoning: str = None):
    """Log AI prompt, response and reasoning for debugging"""
    logger.debug(f"=== {agent_name.upper()} PROMPT ===")
    logger.debug(f"PROMPT:\n{prompt}")
    logger.debug("=" * 50)
    
    if reasoning:
        logger.debug(f"REASONING:\n{reasoning}")
        logger.debug("=" * 50)
    else:
        logger.debug("REASONING: [Not available in response]")
        logger.debug("=" * 50)
    
    if response:
        logger.debug(f"RESPONSE:\n{response}")
        logger.debug("=" * 50)