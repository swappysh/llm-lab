from openai import OpenAI
from .base_agent import Agent
from ..config.settings import GameConfig
from ..utils.logger import get_logger, log_prompt

# Module-level logger
logger = get_logger('chinese_whisper.agents.guesser')


class Guesser(Agent):
    def __init__(self, client: OpenAI, memory_limit: int = None):
        super().__init__("Guesser", client, memory_limit)
        self.philosophy = "I must understand the Communicator's minimal hints and provide accurate answers."
    
    def answer_question(self, question: str, message_from_a: str) -> str:
        prompt = f"""
Question: "{question}"
Hint from Communicator: "{message_from_a}"

Based on the Communicator's hint, what is the answer to this question?
Provide only the answer (1-2 words):
"""
        
        log_prompt(logger, "GUESSER", prompt)
        
        response = self.client.responses.create(
            model=GameConfig.MODEL_NAME,
            input=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_text",
                            "text": prompt
                        }
                    ]
                }
            ],
            text={"format": {"type": "text"}, "verbosity": "low"},
            reasoning={"effort": "medium", "summary": "detailed"}
        )
        
        # Extract text and reasoning from GPT-5-nano response structure
        response_text = ""
        reasoning_text = ""
        
        for output_item in response.output:
            if output_item.type == 'message' and output_item.role == 'assistant':
                for content_item in output_item.content:
                    if content_item.type == 'output_text':
                        response_text = content_item.text.strip()
                        break
            elif output_item.type == 'reasoning':
                if output_item.summary:
                    reasoning_text = '\n'.join([summary.text for summary in output_item.summary])
                else:
                    reasoning_text = output_item.content or ''
        
        log_prompt(logger, "GUESSER", prompt, response_text, reasoning_text)
        return response_text or ""