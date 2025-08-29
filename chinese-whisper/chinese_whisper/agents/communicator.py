from typing import List, Dict
from openai import OpenAI
from .base_agent import Agent


class Communicator(Agent):
    def __init__(self, client: OpenAI):
        super().__init__("Communicator", client)
        self.philosophy = "I must communicate efficiently with minimal words while ensuring comprehension."
    
    def develop_philosophy(self, past_results: List[Dict]) -> str:
        if not past_results:
            return self.philosophy
        
        successful_patterns = []
        failed_patterns = []
        
        for result in past_results[-10:]:  # Analyze last 10 interactions
            if result['success']:
                successful_patterns.append(result['message_from_communicator'])
            else:
                failed_patterns.append(result['message_from_communicator'])
        
        prompt = f"""
Based on these communication patterns, evolve your communication philosophy:

Successful messages: {successful_patterns}
Failed messages: {failed_patterns}

Current philosophy: {self.philosophy}

Provide an evolved philosophy (max 100 words) for efficient communication:
"""
        
        response = self.client.responses.create(
            model="gpt-5-nano",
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
            reasoning={"effort": "low"}
        )
        
        # Extract text from GPT-5-nano response structure
        philosophy_text = ""
        for output_item in response.output:
            if output_item.type == 'message' and output_item.role == 'assistant':
                for content_item in output_item.content:
                    if content_item.type == 'output_text':
                        philosophy_text = content_item.text.strip()
                        break
        self.philosophy = philosophy_text if philosophy_text else self.philosophy
        return self.philosophy
    
    def communicate_answer(self, question: str, answer: str) -> str:
        prompt = f"""
Philosophy: {self.philosophy}

You know the answer to: "{question}"
The answer is: "{answer}"

Communicate this answer to the Guesser using the MINIMUM number of words possible while ensuring they can guess the correct answer. The Guesser only sees your message and the question.

Your message (max 10 words):
"""
        
        response = self.client.responses.create(
            model="gpt-5-nano",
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
            reasoning={"effort": "low"}
        )
        
        # Extract text from GPT-5-nano response structure
        for output_item in response.output:
            if output_item.type == 'message' and output_item.role == 'assistant':
                for content_item in output_item.content:
                    if content_item.type == 'output_text':
                        return content_item.text.strip()
        return ""