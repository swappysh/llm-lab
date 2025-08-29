from openai import OpenAI
from .base_agent import Agent


class Guesser(Agent):
    def __init__(self, client: OpenAI):
        super().__init__("Guesser", client)
        self.philosophy = "I must understand the Communicator's minimal hints and provide accurate answers."
    
    def answer_question(self, question: str, message_from_a: str) -> str:
        prompt = f"""
Question: "{question}"
Hint from Communicator: "{message_from_a}"

Based on the Communicator's hint, what is the answer to this question?
Provide only the answer (1-2 words):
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