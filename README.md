# CLI Quiz Application

A dynamic, command-line interface (CLI) trivia game written in Python. This application fetches real-time questions from the [Open Trivia Database (OpenTDB)](https://opentdb.com/) and saves player scores to a local CSV file.

## 🚀 Features

* **Dynamic Questions:** Fetches unique questions from an API every time you play.
* **Customizable:** User can select the number of questions and difficulty level (Easy, Medium, Hard).
* **Resilient:** Includes error handling for network issues and switches to "Offline Mode" (fallback questions) if the API is unreachable.
* **Data Persistence:** Automatically saves game results (Score, Percentage, Date) to a CSV file.
* **Input Validation:** Robust handling of user inputs to prevent crashes.

## 📋 Prerequisites

* **Python 3.6+**

No external libraries are required. This project uses Python's standard library (`urllib`, `json`, `csv`, `os`, etc.).

## 🛠️ Installation & Usage

1.  **Clone or Download** this repository.
2.  **Navigate** to the project folder in your terminal/command prompt.
3.  **Run** the application:

```bash
python quiz_app.py
