import os
from dotenv import load_dotenv
from chinese_whisper.game.engine import ChineseWhisperGame

load_dotenv()


def main():
    print("Testing dataset loading...")
    game = ChineseWhisperGame()
    print(f'Dataset loaded successfully! Found {len(game.dataset)} Q&A pairs')
    print('First few examples:')
    for i, (q, a) in enumerate(game.dataset[:3]):
        print(f'{i+1}. Q: {q}')
        print(f'   A: {a}')
    
    print("\n" + "="*50)
    
    if not os.getenv('OPENAI_API_KEY'):
        print("Warning: No OPENAI_API_KEY found. Create a .env file with your API key to run the full game.")
        return
    
    print("Running test with gpt-5-nano on entire dataset...")
    
    # Run game across entire dataset with detailed scoring (no debug output for full run)
    results = game.run_game(debug_print=False, show_detailed_scores=True)
    
    game.print_summary()
    game.save_traces()


if __name__ == "__main__":
    main()