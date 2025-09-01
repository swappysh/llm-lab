import json
import os
from datetime import datetime
from typing import Dict, List, Tuple
from openai import OpenAI

from ..agents.communicator import Communicator
from ..agents.guesser import Guesser
from ..data.dataset_loader import DatasetLoader
from ..scoring.reward import RewardCalculator
from ..utils.logger import setup_logging, get_logger

# Module-level logger setup
setup_logging()
logger = get_logger('chinese_whisper.game.engine')


class ChineseWhisperGame:
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        self.reward_calculator = RewardCalculator()
        self.communicator = Communicator(self.client, self.reward_calculator)
        self.guesser = Guesser(self.client)
        self.traces = []
        self.dataset_loader = DatasetLoader()
        self.dataset = self.dataset_loader.load_dataset('dataset.txt')
        
        logger.info("ChineseWhisperGame initialized with %d questions", len(self.dataset))
    
    def run_single_round(self, question: str, correct_answer: str, debug_print: bool = False) -> Dict:
        logger.debug("Starting round: Question='%s', Answer='%s'", question, correct_answer)
        
        philosophy = self.communicator.develop_philosophy(self.traces)
        
        # Print communication context for debugging
        if debug_print:
            self.communicator.print_communication_context(question, correct_answer)
        
        # Use the reward-aware communication method
        message_from_communicator = self.communicator.communicate_answer_with_reward_context(question, correct_answer)
        logger.info("Communicator message: '%s'", message_from_communicator)
        
        guesser_answer = self.guesser.answer_question(question, message_from_communicator)
        logger.info("Guesser answer: '%s'", guesser_answer)
        
        # Use the new reward system to calculate detailed feedback
        feedback = self.communicator.receive_reward_feedback(
            question, correct_answer, message_from_communicator, guesser_answer
        )
        
        # Get the latest attempt for detailed scoring
        latest_attempt = self.reward_calculator.history[-1]
        score_breakdown = latest_attempt.score_breakdown
        success = latest_attempt.success
        word_count = latest_attempt.message_length
        total_score = score_breakdown.total_score
        
        trace = {
            'timestamp': datetime.now().isoformat(),
            'question': question,
            'correct_answer': correct_answer,
            'communicator_philosophy': philosophy,
            'message_from_communicator': message_from_communicator,
            'guesser_answer': guesser_answer,
            'success': success,
            'word_count': word_count,
            'score': total_score,  # Now using the detailed reward score
            'score_breakdown': score_breakdown.to_dict(),
            'feedback': feedback
        }
        
        self.traces.append(trace)
        return trace
    
    def run_game(self, num_questions: int = None, debug_print: bool = False, show_detailed_scores: bool = True) -> List[Dict]:
        questions_to_run = num_questions or len(self.dataset)
        questions_to_run = min(questions_to_run, len(self.dataset))
        
        # Log everything instead of writing to files
        def log_and_print(message: str):
            print(message)
            logger.info(message)
        
        logger.info("=" * 80)
        log_and_print(f"Starting Chinese Whisper Game with {questions_to_run} questions...")
        if show_detailed_scores:
            log_and_print("Using detailed reward system with answer word penalties...")
        logger.info("=" * 80)
        
        results = []
        for i in range(questions_to_run):
            question, correct_answer = self.dataset[i]
            log_and_print(f"Question {i+1}: {question}")
            
            result = self.run_single_round(question, correct_answer, debug_print)
            results.append(result)
            
            log_and_print(f"  Correct Answer: {correct_answer}")
            log_and_print(f"  Communicator Message: '{result['message_from_communicator']}'")
            log_and_print(f"  Guesser Answer: '{result['guesser_answer']}'")
            log_and_print(f"  Success: {result['success']} | Score: {result['score']}")
            log_and_print(f"  Word Count: {result['word_count']}")
            
            # Show detailed score breakdown
            if show_detailed_scores and 'score_breakdown' in result:
                breakdown = result['score_breakdown']
                log_and_print(f"  Score Breakdown:")
                log_and_print(f"    Success: {breakdown['success_score']} pts - {breakdown['success_reason']}")
                log_and_print(f"    Efficiency: {breakdown['efficiency_score']} pts - {breakdown['efficiency_reason']}")
                log_and_print(f"    Penalty: {breakdown['penalty_score']} pts - {breakdown['penalty_reason']}")
                log_and_print(f"    Answer Word Penalty: {breakdown['answer_word_penalty']} pts - {breakdown['answer_word_reason']}")
                log_and_print(f"    TOTAL: {breakdown['total_score']} pts")
            
            log_and_print("")
        
        # Log summary instead of writing to file
        self._log_summary(results)
        
        # Log traces instead of writing to file
        self._log_traces()
        
        logger.info("=" * 80)
        logger.info("Game completed - all data logged above")
        logger.info("=" * 80)
        return results
    
    def _log_summary(self, results: List[Dict]):
        """Log game summary instead of writing to file"""
        if not self.traces:
            return
        
        total_questions = len(self.traces)
        successful = sum(1 for trace in self.traces if trace['success'])
        total_score = sum(trace['score'] for trace in self.traces)
        avg_word_count = sum(trace['word_count'] for trace in self.traces) / total_questions
        
        logger.info("=" * 80)
        logger.info("GAME SUMMARY")
        logger.info("=" * 80)
        logger.info("Total Questions: %d", total_questions)
        logger.info("Successful Communications: %d (%.1f%%)", successful, successful/total_questions*100)
        logger.info("Total Score: %s", total_score)
        logger.info("Average Word Count: %.1f", avg_word_count)
        logger.info("Success Rate: %.1f%%", successful/total_questions*100)
        logger.info("=" * 80)
    
    def _log_traces(self):
        """Log traces data instead of writing to file"""
        if not self.traces:
            return
        
        logger.info("=" * 80)
        logger.info("DETAILED TRACES")
        logger.info("=" * 80)
        
        # Log each trace individually for better readability
        for i, trace in enumerate(self.traces, 1):
            logger.info("--- Trace %d ---", i)
            logger.info("Question: %s", trace.get('question', 'N/A'))
            logger.info("Correct Answer: %s", trace.get('correct_answer', 'N/A'))
            logger.info("Communicator Message: %s", trace.get('message_from_communicator', 'N/A'))
            logger.info("Guesser Answer: %s", trace.get('guesser_answer', 'N/A'))
            logger.info("Success: %s | Score: %s", trace.get('success', False), trace.get('score', 0))
            if trace.get('score_breakdown'):
                breakdown = trace['score_breakdown']
                logger.info("  Success: %s pts - %s", breakdown.get('success_score'), breakdown.get('success_reason'))
                logger.info("  Efficiency: %s pts - %s", breakdown.get('efficiency_score'), breakdown.get('efficiency_reason'))
                logger.info("  Penalty: %s pts - %s", breakdown.get('penalty_score'), breakdown.get('penalty_reason'))
                logger.info("  Answer Word Penalty: %s pts - %s", breakdown.get('answer_word_penalty'), breakdown.get('answer_word_reason'))
        
        logger.info("=" * 80)
    
    def save_traces(self, filename: str = None):
        """Save traces to file - optional for analysis, main output is in logs"""
        if filename is None:
            filename = f"traces_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(filename, 'w') as f:
            json.dump(self.traces, f, indent=2)
        
        logger.info("Traces also saved to file: %s (for optional analysis)", filename)
        print(f"Traces saved to {filename}")
    
    def print_summary(self, save_separate_file: bool = False):
        """Print game summary. Main summary is already logged, file save is optional."""
        if not self.traces:
            print("No traces to summarize.")
            logger.warning("No traces available to summarize")
            return
        
        total_questions = len(self.traces)
        successful = sum(1 for trace in self.traces if trace['success'])
        total_score = sum(trace['score'] for trace in self.traces)
        avg_word_count = sum(trace['word_count'] for trace in self.traces) / total_questions
        
        summary = [
            "\n=== GAME SUMMARY ===",
            f"Total Questions: {total_questions}",
            f"Successful Communications: {successful} ({successful/total_questions*100:.1f}%)",
            f"Total Score: {total_score}",
            f"Average Word Count: {avg_word_count:.1f}",
            f"Success Rate: {successful/total_questions*100:.1f}%"
        ]
        
        for line in summary:
            print(line)
        
        # Optionally save summary to a separate file for analysis
        if save_separate_file:
            summary_filename = f"summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            with open(summary_filename, 'w') as f:
                f.write('\n'.join(summary))
            logger.info("Summary also saved to file: %s (for optional analysis)", summary_filename)
            print(f"Summary saved to {summary_filename}")
        else:
            print("(Complete summary already logged above)")