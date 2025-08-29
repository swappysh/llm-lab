import json
import os
from datetime import datetime
from typing import Dict, List, Tuple
from openai import OpenAI

from ..agents.communicator import Communicator
from ..agents.guesser import Guesser
from ..data.dataset_loader import DatasetLoader


class ChineseWhisperGame:
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        self.communicator = Communicator(self.client)
        self.guesser = Guesser(self.client)
        self.traces = []
        self.dataset_loader = DatasetLoader()
        self.dataset = self.dataset_loader.load_dataset('dataset.txt')
    
    def evaluate_answer(self, correct_answer: str, guesser_answer: str) -> bool:
        return correct_answer.lower().strip() in guesser_answer.lower().strip() or \
               guesser_answer.lower().strip() in correct_answer.lower().strip()
    
    def run_single_round(self, question: str, correct_answer: str) -> Dict:
        philosophy = self.communicator.develop_philosophy(self.traces)
        
        message_from_communicator = self.communicator.communicate_answer(question, correct_answer)
        
        guesser_answer = self.guesser.answer_question(question, message_from_communicator)
        
        success = self.evaluate_answer(correct_answer, guesser_answer)
        
        word_count = len(message_from_communicator.split())
        score = (10 - word_count) if success else 0
        
        trace = {
            'timestamp': datetime.now().isoformat(),
            'question': question,
            'correct_answer': correct_answer,
            'communicator_philosophy': philosophy,
            'message_from_communicator': message_from_communicator,
            'guesser_answer': guesser_answer,
            'success': success,
            'word_count': word_count,
            'score': score
        }
        
        self.traces.append(trace)
        return trace
    
    def run_game(self, num_questions: int = None) -> List[Dict]:
        questions_to_run = num_questions or len(self.dataset)
        questions_to_run = min(questions_to_run, len(self.dataset))
        
        # Create log file for this run
        log_filename = f"game_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        
        def log_and_print(message: str):
            print(message)
            with open(log_filename, 'a', encoding='utf-8') as f:
                f.write(message + '\n')
        
        log_and_print(f"Starting Chinese Whisper Game with {questions_to_run} questions...\n")
        
        results = []
        for i in range(questions_to_run):
            question, correct_answer = self.dataset[i]
            log_and_print(f"Question {i+1}: {question}")
            
            result = self.run_single_round(question, correct_answer)
            results.append(result)
            
            log_and_print(f"  Correct Answer: {correct_answer}")
            log_and_print(f"  Communicator Message: '{result['message_from_communicator']}'")
            log_and_print(f"  Guesser Answer: '{result['guesser_answer']}'")
            log_and_print(f"  Success: {result['success']} | Score: {result['score']}")
            log_and_print(f"  Word Count: {result['word_count']}\n")
        
        log_and_print(f"Game completed. Log saved to {log_filename}")
        return results
    
    def save_traces(self, filename: str = None):
        if filename is None:
            filename = f"traces_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(filename, 'w') as f:
            json.dump(self.traces, f, indent=2)
        
        print(f"Traces saved to {filename}")
    
    def print_summary(self):
        if not self.traces:
            print("No traces to summarize.")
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
        
        # Also save summary to a separate file
        summary_filename = f"summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(summary_filename, 'w') as f:
            f.write('\n'.join(summary))
        print(f"Summary saved to {summary_filename}")