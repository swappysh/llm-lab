from typing import List, Dict, Optional
from openai import OpenAI
from .base_agent import Agent
from ..scoring.reward import RewardCalculator, RewardFeedback
from ..config.settings import GameConfig
from ..utils.logger import get_logger, log_prompt

# Module-level logger
logger = get_logger('chinese_whisper.agents.communicator')


class Communicator(Agent):
    def __init__(self, client: OpenAI, reward_calculator: Optional[RewardCalculator] = None, memory_limit: int = None):
        super().__init__("Communicator", client, memory_limit)
        self.philosophy = "I must communicate efficiently with minimal words while ensuring comprehension."
        self.reward_calculator = reward_calculator or RewardCalculator()
        self.reward_feedback = RewardFeedback(self.reward_calculator)
    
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
        
        # Get reward context
        reward_context = ""
        if len(self.reward_calculator.history) > 0:
            recent_performance = self.reward_calculator.get_recent_performance(10)
            reward_summary = self.get_reward_history_for_learning()
            
            reward_context = f"""
Performance metrics from last 10 attempts:
- Success rate: {recent_performance['success_rate']*100:.0f}%
- Average message length: {recent_performance['average_length']:.1f} words
- Average score: {recent_performance['average_score']:.1f} points
- Total attempts: {recent_performance['total_attempts']}

Key reward patterns:
{reward_summary}
"""
        
        prompt = f"""
Your goal is to MAXIMIZE your reward score. Analyze the patterns below:

Successful messages: {successful_patterns}
Failed messages: {failed_patterns}

{reward_context}

Current philosophy: {self.philosophy}

CRITICAL INSIGHT: You're getting massive -20pt penalties for using exact answer words! The scoring system heavily penalizes using the direct answer. Your target is to get HIGHER POSITIVE SCORES by communicating the answer WITHOUT using the exact answer words.

Evolve your philosophy (max 100 words) to maximize rewards by avoiding direct answer words while ensuring successful communication:
"""
        
        log_prompt(logger, "COMMUNICATOR_PHILOSOPHY", prompt)
        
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
        philosophy_text = ""
        reasoning_text = ""
        
        for output_item in response.output:
            if output_item.type == 'message' and output_item.role == 'assistant':
                for content_item in output_item.content:
                    if content_item.type == 'output_text':
                        philosophy_text = content_item.text.strip()
                        break
            elif output_item.type == 'reasoning':
                if output_item.summary:
                    reasoning_text = '\n'.join([summary.text for summary in output_item.summary])
                else:
                    reasoning_text = output_item.content or ''
        
        log_prompt(logger, "COMMUNICATOR_PHILOSOPHY", prompt, philosophy_text, reasoning_text)
        
        self.philosophy = philosophy_text if philosophy_text else self.philosophy
        return self.philosophy
    
    def communicate_answer(self, question: str, answer: str) -> str:
        prompt = f"""
Philosophy: {self.philosophy}

You know the answer to: "{question}"
The answer is: "{answer}"

CRITICAL: You get -20 points penalty for using exact answer words! Maximize your reward by avoiding the answer words completely.

Communicate this answer to the Guesser using the MINIMUM number of words possible while ensuring they can guess the correct answer. The Guesser only sees your message and the question.

Avoid exact answer words to prevent massive penalties! Use synonyms, descriptions, or hints instead.

Your message (max 10 words):
"""
        
        log_prompt(logger, "COMMUNICATOR_SIMPLE", prompt)
        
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
        
        log_prompt(logger, "COMMUNICATOR_SIMPLE", prompt, response_text, reasoning_text)
        return response_text or ""
    
    def print_communication_context(self, question: str, answer: str) -> None:
        """Print all fields and context being sent to the communicator for debugging"""
        print("=" * 80)
        print("COMMUNICATOR INPUT CONTEXT")
        print("=" * 80)
        
        print(f"QUESTION: {question}")
        print(f"CORRECT ANSWER: {answer}")
        print(f"CURRENT PHILOSOPHY: {self.philosophy}")
        print()
        
        # Get learning context
        if len(self.reward_calculator.history) > 0:
            recent_performance = self.reward_calculator.get_recent_performance(5)
            print("RECENT PERFORMANCE:")
            print(f"  Success Rate: {recent_performance['success_rate']*100:.0f}%")
            print(f"  Average Length: {recent_performance['average_length']:.1f} words")
            print(f"  Average Score: {recent_performance['average_score']} pts")
            print(f"  Total Attempts: {recent_performance['total_attempts']}")
            print()
            
            print("DETAILED REWARD HISTORY:")
            learning_summary = self.get_reward_history_for_learning()
            print(learning_summary)
            print()
        else:
            print("NO PREVIOUS ATTEMPTS - FIRST COMMUNICATION")
            print()
        
        print("MEMORY CONTENTS:")
        if self.memory:
            for i, memory in enumerate(self.memory[-3:], 1):  # Show last 3 memories
                print(f"  Memory {i}:")
                if 'question' in memory:
                    print(f"    Question: {memory['question']}")
                    print(f"    Message: {memory['communicated_message']}")
                    print(f"    Success: {memory['success']}")
                    if 'score_breakdown' in memory:
                        breakdown = memory['score_breakdown']
                        print(f"    Score: {breakdown['total_score']} pts")
                print()
        else:
            print("  No memories yet")
            print()
        
        # Generate and show the complete prompt
        learning_context = ""
        if len(self.reward_calculator.history) > 0:
            recent_performance = self.reward_calculator.get_recent_performance(5)
            learning_context = f"""
Recent performance: {recent_performance['success_rate']*100:.0f}% success, avg {recent_performance['average_length']:.1f} words, avg score {recent_performance['average_score']} pts

Key lessons from past attempts:
{self.get_reward_history_for_learning()}

"""
        
        full_prompt = f"""
Philosophy: {self.philosophy}

{learning_context}

You know the answer to: "{question}"
The answer is: "{answer}"

Communicate this answer to the Guesser using the MINIMUM number of words possible while ensuring they can guess the correct answer. The Guesser only sees your message and the question.

Consider your past performance and scoring patterns shown above. Focus on clarity and brevity.

Your message (max 10 words):
"""
        
        print("COMPLETE PROMPT SENT TO GPT-5-NANO:")
        print("-" * 40)
        print(full_prompt)
        print("-" * 40)
        print("=" * 80)
    
    def receive_reward_feedback(self, question: str, correct_answer: str, 
                              communicated_message: str, guessed_answer: str) -> str:
        """Receive feedback on a communication attempt with detailed scoring"""
        score_breakdown, attempt = self.reward_calculator.add_attempt(
            question, correct_answer, communicated_message, guessed_answer
        )
        
        # Generate detailed feedback
        feedback = self.reward_feedback.generate_detailed_feedback(attempt)
        
        # Add to memory for learning
        self.add_memory({
            'question': question,
            'correct_answer': correct_answer,
            'communicated_message': communicated_message,
            'guessed_answer': guessed_answer,
            'success': attempt.success,
            'score_breakdown': score_breakdown.to_dict(),
            'feedback': feedback
        })
        
        return feedback
    
    def get_reward_history_for_learning(self) -> str:
        """Get detailed reward history to inform future communication strategies"""
        return self.reward_feedback.get_learning_summary()
    
    def communicate_answer_with_reward_context(self, question: str, answer: str) -> str:
        """Enhanced communication that considers past reward feedback"""
        # Get learning context from previous attempts
        learning_context = ""
        if len(self.reward_calculator.history) > 0:
            recent_performance = self.reward_calculator.get_recent_performance(5)
            learning_context = f"""
Recent performance: {recent_performance['success_rate']*100:.0f}% success, avg {recent_performance['average_length']:.1f} words, avg score {recent_performance['average_score']} pts

Key lessons from past attempts:
{self.get_reward_history_for_learning()}

"""
        
        prompt = f"""
Philosophy: {self.philosophy}

{learning_context}

You know the answer to: "{question}"
The answer is: "{answer}"

CRITICAL SCORING RULE: You get -20 points penalty for using any word from the exact answer! To maximize your reward, you must communicate the answer WITHOUT using the exact answer words.

Communicate this answer to the Guesser using the MINIMUM number of words possible while ensuring they can guess the correct answer. The Guesser only sees your message and the question.

Remember: Avoid the exact answer words to prevent massive point penalties! Focus on synonyms, descriptions, or hints.

Your message (max 10 words):
"""
        
        log_prompt(logger, "COMMUNICATOR_REWARD_CONTEXT", prompt)
        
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
        
        log_prompt(logger, "COMMUNICATOR_REWARD_CONTEXT", prompt, response_text, reasoning_text)
        return response_text or ""