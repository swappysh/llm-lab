from typing import List, Tuple


class DatasetLoader:
    def load_dataset(self, filename: str = 'dataset.txt') -> List[Tuple[str, str]]:
        qa_pairs = []
        with open(filename, 'r') as f:
            lines = f.readlines()
        
        for line in lines:
            if '?' in line and '**' in line:
                parts = line.strip().split('**')
                if len(parts) >= 2:
                    question_part = parts[0].strip()
                    answer = parts[1].strip()
                    
                    if '. ' in question_part:
                        question = question_part.split('. ', 1)[1]
                        qa_pairs.append((question, answer))
        
        return qa_pairs