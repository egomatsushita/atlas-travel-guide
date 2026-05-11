# Atlas Travel Guide

A conversational travel assistant for planning trips and exploring destinations, powered by OpenAI. Atlas acts as an expert guide for the fictional tourism company **Horizon & Co. Expeditions**.

![Atlas Chat](.github/assets/atlas-chat.gif)

## Features

- Conversational chat loop with context memory
- Travel-scoped responses: landmarks, distances, accommodations, dining, culture, and local tips
- Branded welcome, farewell, and reset experience
- Structured output format for destination listings

## Requirements

- Python 3.12+
- [uv](https://github.com/astral-sh/uv)

## Setup

1. Clone the repository and install dependencies:

   ```bash
   uv sync
   ```

2. Copy `.env.example` to `.env` and fill in your values:

   ```bash
   cp .env.example .env
   ```

   | Variable | Description |
   |---|---|
   | `OPENAI_API_KEY` | Your OpenAI API key |
   | `OPENAI_MODEL` | Model to use (e.g. `gpt-4o`) |

## Usage

```bash
uv run main.py
```

### Chat commands

| Command | Description |
|---|---|
| `reset` | Reset the conversation |
| `quit` | Exit the app |
