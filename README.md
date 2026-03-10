# ChiakiBot

An automated Selenium based bot designed to play character guessing quizzes on the chiaki.site anime database. It utilizes browser automation to learn answers over time by recording correct guesses and applying them in subsequent runs.

## Features

- Local dataset building by automating quiz attempts and logging the correct answers
- Play mode that automatically reads the screen and cross references the local database for rapid solving
- Multi instance support using Pythons multiprocessing library for faster data collection
- Robust error handling for dynamic web elements and page reloads

## Tech Stack

- Python 3.9+
- Selenium WebDriver
- BeautifulSoup4 (for rapid DOM parsing)
- Concurrent execution via `multiprocessing`

## Prerequisites

- Python 3.9 or higher
- Chrome Browser
- ChromeDriver (managed automatically via `webdriver_manager`)

## Installation

1. Clone this repository:
```bash
git clone https://github.com/Naguroka/ChiakiBot.git
cd ChiakiBot
```

2. Install dependencies:
```bash
pip install selenium webdriver-manager beautifulsoup4
```

## Usage

**Run the bot:**
```bash
python main.py
```

When started, you can configure:
- **Mode:** Data collection vs Play mode
- **Instances:** Number of concurrent browsers to spawn for data gathering

## Disclaimer

This bot is for educational purposes regarding web scraping, DOM interaction, and browser automation. Heavy automated polling may violate the host websites Terms of Service. Be respectful of server load and rate limits.

## Project Structure

```
ChiakiBot/
  main.py           # Core logic and multi processing setup
  chiaki_answers.txt# Local database of learned answers
```
