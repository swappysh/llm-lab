# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is an experimental AI communication project implementing a "Chinese whisper" game between two agents. The goal is to have Agent A receive facts/information and communicate them to Agent B using minimal words, with rewards based on communication efficiency and comprehension accuracy.

## Core Concepts

**Agents**: 
- Agent A: Receives facts/answers and must communicate them efficiently
- Agent B: Receives questions and must understand the communicated information

**Reward System**: Based on message length (shorter is better) and comprehension accuracy (B understands A correctly)

**Memory Components**:
- Transaction history for learning from past interactions
- Scratch pad for temporary working memory  
- Philosophy book for evolving communication strategies

**Data Requirements**:
- Fact dataset in question-answer format
- A gets the answers, B gets the questions

## Development Status

This project is in the conceptual/planning phase. No implementation has been started yet.

## Future Architecture Considerations

When implementing this system, consider:
- Separate modules for each agent type
- Memory storage and retrieval systems
- Reward calculation mechanisms
- Communication protocol between agents
- Fact dataset management and loading
- Logging and analysis tools for studying communication patterns
- No defensive coding
- use uv