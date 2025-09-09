# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is an experimental AI communication project implementing a "Chinese whisper" game between two agents using OpenAI's API. Agent A (Communicator) receives answers and must communicate them efficiently to Agent B (Guesser) who has the questions, with rewards based on communication efficiency and comprehension accuracy.

## Common Development Commands

```bash
# Install dependencies with uv
uv pip install -r pyproject.toml

# Run the main game
uv run python main.py

# Set up environment
cp .env.example .env
# Add your OPENAI_API_KEY to .env file
```

## High-Level Architecture

The codebase follows a modular architecture with clear separation of concerns:

### Core Game Engine (`chinese_whisper/game/engine.py`)
- `ChineseWhisperGame` class orchestrates the entire game flow
- Manages rounds, scoring, and logging
- Integrates all components (agents, dataset, reward system)
- Provides detailed logging instead of file output for better debugging

### Agent System (`chinese_whisper/agents/`)
- **Base Agent**: Abstract foundation for all agents
- **Communicator**: Receives correct answers, develops communication philosophy based on reward feedback, optimizes for minimal word count
- **Guesser**: Receives questions and communicator's messages, attempts to answer correctly

### Reward System (`chinese_whisper/scoring/reward.py`)
- `RewardCalculator`: Sophisticated scoring system with:
  - Success points (correct answer)
  - Efficiency points (message brevity)
  - Penalty system for using answer words
  - Historical performance tracking
- `RewardFeedback`: Provides detailed feedback to agents for learning

### Memory and Learning
- Transaction history tracking in `ChineseWhisperGame.traces`
- Philosophy development in `Communicator.develop_philosophy()` based on past performance
- Reward history analysis for pattern recognition

### Data Management (`chinese_whisper/data/dataset_loader.py`)
- Loads Q&A pairs from `dataset.txt`
- Currently contains 35 fictional questions about imaginary worlds

### Logging System (`chinese_whisper/utils/logger.py`)
- Centralized logging configuration using Python's logging module
- Detailed prompt debugging in `prompt_debug.log`
- Main game logs in `chinese_whisper.log`

## Current Implementation Status

The project is fully implemented with:
- Complete game engine with round management
- Two AI agents (Communicator and Guesser) using GPT models
- Sophisticated reward system with detailed scoring breakdowns
- Memory and learning mechanisms
- Comprehensive logging system
- Dataset of 35 fictional Q&A pairs for testing

The system currently runs with OpenAI's API (requires OPENAI_API_KEY in .env file).

## Development Notes

- Uses `uv` package manager for dependency management
- No defensive coding practices (as specified)
- Heavy emphasis on logging over file outputs for better debugging
- Reward system includes penalties for using answer words directly