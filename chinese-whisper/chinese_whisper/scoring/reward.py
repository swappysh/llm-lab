from typing import List, Dict, Tuple
from dataclasses import dataclass
import json
import time
from ..config.settings import GameConfig


@dataclass
class ScoreBreakdown:
    """Detailed breakdown of how a score was calculated"""
    success_score: float
    success_reason: str
    efficiency_score: float
    efficiency_reason: str
    penalty_score: float
    penalty_reason: str
    answer_word_penalty: float
    answer_word_reason: str
    total_score: float
    
    def to_dict(self) -> Dict:
        return {
            'success_score': self.success_score,
            'success_reason': self.success_reason,
            'efficiency_score': self.efficiency_score,
            'efficiency_reason': self.efficiency_reason,
            'penalty_score': self.penalty_score,
            'penalty_reason': self.penalty_reason,
            'answer_word_penalty': self.answer_word_penalty,
            'answer_word_reason': self.answer_word_reason,
            'total_score': self.total_score
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'ScoreBreakdown':
        return cls(**data)


@dataclass
class CommunicationAttempt:
    """Represents a single communication attempt with its outcome and detailed scoring"""
    question: str
    correct_answer: str
    communicated_message: str
    guessed_answer: str
    success: bool
    message_length: int
    timestamp: float
    score_breakdown: ScoreBreakdown
    
    def to_dict(self) -> Dict:
        return {
            'question': self.question,
            'correct_answer': self.correct_answer,
            'communicated_message': self.communicated_message,
            'guessed_answer': self.guessed_answer,
            'success': self.success,
            'message_length': self.message_length,
            'timestamp': self.timestamp,
            'score_breakdown': self.score_breakdown.to_dict()
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'CommunicationAttempt':
        return cls(
            question=data['question'],
            correct_answer=data['correct_answer'],
            communicated_message=data['communicated_message'],
            guessed_answer=data['guessed_answer'],
            success=data['success'],
            message_length=data['message_length'],
            timestamp=data['timestamp'],
            score_breakdown=ScoreBreakdown.from_dict(data['score_breakdown'])
        )


class RewardCalculator:
    """Calculates and tracks rewards for communication efficiency with detailed breakdowns"""
    
    def __init__(self, max_message_length: int = None, success_weight: float = None, 
                 length_penalty: float = None, answer_word_penalty: float = None):
        self.max_message_length = max_message_length or GameConfig.MAX_HINT_WORDS
        self.success_weight = success_weight or GameConfig.SUCCESS_WEIGHT
        self.length_penalty = length_penalty or GameConfig.LENGTH_PENALTY
        self.answer_word_penalty = answer_word_penalty or GameConfig.ANSWER_WORD_PENALTY
        self.history: List[CommunicationAttempt] = []
    
    def calculate_detailed_reward(self, question: str, correct_answer: str, 
                                communicated_message: str, guessed_answer: str) -> ScoreBreakdown:
        """Calculate reward with detailed breakdown and reasoning"""
        success = self._evaluate_success(correct_answer, guessed_answer)
        message_length = len(communicated_message.split())
        
        # Success component
        if success:
            success_score = self.success_weight
            success_reason = f"Correct communication! Answer '{guessed_answer}' matches '{correct_answer}'"
        else:
            success_score = 0.0
            similarity = self._calculate_similarity(correct_answer, guessed_answer)
            success_reason = f"Incorrect communication. Answer '{guessed_answer}' vs correct '{correct_answer}' (similarity: {similarity:.1%})"
        
        # Efficiency component
        if message_length <= self.max_message_length:
            length_efficiency = max(0, self.max_message_length - message_length)
            efficiency_score = length_efficiency * (self.success_weight / self.max_message_length)
            efficiency_reason = f"Efficient messaging: {message_length} words (saved {length_efficiency} words from max {self.max_message_length})"
        else:
            over_limit = message_length - self.max_message_length
            efficiency_score = -over_limit * GameConfig.OVER_LIMIT_PENALTY_MULTIPLIER  # Penalty for going over limit
            efficiency_reason = f"Message too long: {message_length} words ({over_limit} over limit of {self.max_message_length})"
        
        # Answer word penalty - heavy penalty for using words from the correct answer
        answer_words_used = self._detect_answer_words_in_message(correct_answer, communicated_message)
        if answer_words_used:
            answer_word_penalty = -len(answer_words_used) * self.answer_word_penalty
            answer_word_reason = f"MAJOR VIOLATION: Used {len(answer_words_used)} answer word(s): {', '.join(answer_words_used)} (penalty: {-answer_word_penalty} pts)"
        else:
            answer_word_penalty = 0.0
            answer_word_reason = "No answer words detected in message"
        
        # Penalty component
        if not success and message_length > 5:
            penalty_score = -message_length * self.length_penalty
            penalty_reason = f"Length penalty: {message_length} words × {self.length_penalty} penalty (failed communication)"
        elif not success:
            penalty_score = -self.length_penalty
            penalty_reason = f"Base failure penalty: {self.length_penalty}"
        else:
            penalty_score = 0.0
            penalty_reason = "No penalty (successful communication)"
        
        total_score = success_score + efficiency_score + penalty_score + answer_word_penalty
        
        return ScoreBreakdown(
            success_score=round(success_score, 2),
            success_reason=success_reason,
            efficiency_score=round(efficiency_score, 2),
            efficiency_reason=efficiency_reason,
            penalty_score=round(penalty_score, 2),
            penalty_reason=penalty_reason,
            answer_word_penalty=round(answer_word_penalty, 2),
            answer_word_reason=answer_word_reason,
            total_score=round(total_score, 2)
        )
    
    def add_attempt(self, question: str, correct_answer: str, 
                   communicated_message: str, guessed_answer: str) -> Tuple[ScoreBreakdown, CommunicationAttempt]:
        """Add a communication attempt and calculate detailed reward breakdown"""
        success = self._evaluate_success(correct_answer, guessed_answer)
        message_length = len(communicated_message.split())
        score_breakdown = self.calculate_detailed_reward(question, correct_answer, communicated_message, guessed_answer)
        
        attempt = CommunicationAttempt(
            question=question,
            correct_answer=correct_answer,
            communicated_message=communicated_message,
            guessed_answer=guessed_answer,
            success=success,
            message_length=message_length,
            timestamp=time.time(),
            score_breakdown=score_breakdown
        )
        
        self.history.append(attempt)
        return score_breakdown, attempt
    
    def _evaluate_success(self, correct_answer: str, guessed_answer: str) -> bool:
        """Evaluate if the communication was successful"""
        return self._calculate_similarity(correct_answer, guessed_answer) >= GameConfig.SUCCESS_SIMILARITY_THRESHOLD
    
    def _calculate_similarity(self, correct_answer: str, guessed_answer: str) -> float:
        """Calculate similarity between correct and guessed answers"""
        correct = correct_answer.lower().strip()
        guessed = guessed_answer.lower().strip()
        
        # Exact match
        if correct == guessed:
            return 1.0
        
        # Check word overlap
        correct_words = set(correct.split())
        guessed_words = set(guessed.split())
        
        if len(correct_words) == 0:
            return 0.0
            
        overlap = len(correct_words.intersection(guessed_words))
        return overlap / len(correct_words)
    
    def _detect_answer_words_in_message(self, correct_answer: str, communicated_message: str) -> List[str]:
        """Detect if communicator used words from the correct answer"""
        answer_words = set(word.lower().strip('.,!?;:"()[]{}') 
                          for word in correct_answer.split())
        
        message_words = set(word.lower().strip('.,!?;:"()[]{}') 
                           for word in communicated_message.split())
        
        # Find intersection - words that appear in both
        violations = list(answer_words.intersection(message_words))
        
        return violations
    
    def get_all_scores_with_reasons(self, n: int = None) -> List[Dict]:
        """Get detailed scores and reasons for recent attempts"""
        attempts = self.history[-n:] if n else self.history
        
        results = []
        for i, attempt in enumerate(attempts, 1):
            results.append({
                'attempt_number': len(self.history) - len(attempts) + i,
                'question': attempt.question,
                'message': attempt.communicated_message,
                'success': attempt.success,
                'breakdown': {
                    'success': f"{attempt.score_breakdown.success_score} pts - {attempt.score_breakdown.success_reason}",
                    'efficiency': f"{attempt.score_breakdown.efficiency_score} pts - {attempt.score_breakdown.efficiency_reason}",
                    'penalty': f"{attempt.score_breakdown.penalty_score} pts - {attempt.score_breakdown.penalty_reason}",
                    'answer_word_penalty': f"{attempt.score_breakdown.answer_word_penalty} pts - {attempt.score_breakdown.answer_word_reason}",
                    'total': f"{attempt.score_breakdown.total_score} pts total"
                }
            })
        
        return results
    
    def get_recent_performance(self, n: int = 10) -> Dict:
        """Get performance statistics for the last n attempts"""
        recent_attempts = self.history[-n:]
        if not recent_attempts:
            return {'average_score': 0.0, 'success_rate': 0.0, 'average_length': 0.0}
        
        scores = [attempt.score_breakdown.total_score for attempt in recent_attempts]
        successes = sum(1 for attempt in recent_attempts if attempt.success)
        lengths = [attempt.message_length for attempt in recent_attempts]
        
        return {
            'average_score': round(sum(scores) / len(scores), 2),
            'success_rate': round(successes / len(recent_attempts), 2),
            'average_length': round(sum(lengths) / len(lengths), 2),
            'total_attempts': len(recent_attempts),
            'score_range': {'min': min(scores), 'max': max(scores)}
        }
    
    def save_history(self, filepath: str):
        """Save reward history to file"""
        data = [attempt.to_dict() for attempt in self.history]
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
    
    def load_history(self, filepath: str):
        """Load reward history from file"""
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
            self.history = [CommunicationAttempt.from_dict(attempt) for attempt in data]
        except FileNotFoundError:
            self.history = []


class RewardFeedback:
    """Provides structured feedback to agents based on detailed rewards"""
    
    def __init__(self, reward_calculator: RewardCalculator):
        self.reward_calculator = reward_calculator
    
    def generate_detailed_feedback(self, latest_attempt: CommunicationAttempt) -> str:
        """Generate detailed feedback with score breakdown"""
        breakdown = latest_attempt.score_breakdown
        
        feedback_lines = [
            f"=== Communication Attempt Results ===",
            f"Message: '{latest_attempt.communicated_message}'",
            f"Success: {'✓' if latest_attempt.success else '✗'}",
            f"",
            f"Score Breakdown:",
            f"  Success: {breakdown.success_score} pts - {breakdown.success_reason}",
            f"  Efficiency: {breakdown.efficiency_score} pts - {breakdown.efficiency_reason}",
            f"  Penalty: {breakdown.penalty_score} pts - {breakdown.penalty_reason}",
            f"  Answer Word Penalty: {breakdown.answer_word_penalty} pts - {breakdown.answer_word_reason}",
            f"  TOTAL: {breakdown.total_score} pts"
        ]
        
        # Add performance context
        performance = self.reward_calculator.get_recent_performance(5)
        if performance['total_attempts'] > 1:
            feedback_lines.extend([
                f"",
                f"Recent Performance (last {performance['total_attempts']} attempts):",
                f"  Average Score: {performance['average_score']} pts",
                f"  Success Rate: {performance['success_rate']*100:.0f}%",
                f"  Average Length: {performance['average_length']:.1f} words"
            ])
        
        return "\n".join(feedback_lines)
    
    def get_learning_summary(self) -> str:
        """Generate a summary of all past scores for learning"""
        all_scores = self.reward_calculator.get_all_scores_with_reasons(10)  # Last 10 attempts
        
        if not all_scores:
            return "No previous attempts to learn from."
        
        summary_lines = [
            f"=== Learning from {len(all_scores)} Recent Attempts ===",
            ""
        ]
        
        for score_data in all_scores:
            summary_lines.extend([
                f"Attempt #{score_data['attempt_number']}: {score_data['message']} ({'SUCCESS' if score_data['success'] else 'FAILED'})",
                f"  {score_data['breakdown']['success']}",
                f"  {score_data['breakdown']['efficiency']}",
                f"  {score_data['breakdown']['penalty']}",
                f"  {score_data['breakdown']['answer_word_penalty']}",
                f"  → {score_data['breakdown']['total']}",
                ""
            ])
        
        return "\n".join(summary_lines)