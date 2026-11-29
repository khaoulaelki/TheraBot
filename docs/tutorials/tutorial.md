# TheraBot – User Tutorial

## 1. Introduction

This tutorial explains how to install, configure, run, and interact with the TheraBot application.

TheraBot is an educational AI chatbot prototype built with Python. It uses Flask for the backend, Streamlit for the frontend, and the DialoGPT-small conversational model to generate responses.

**Note:** TheraBot is an educational prototype, not a medical service or a substitute for professional mental health support.

## 2. Prerequisites

Before starting, make sure you have installed:

- Python 3.13 or later.
- Git.
- uv (Python package and project manager).
- An internet connection to download the pre-trained AI model.

## 3. Download the project

Clone the GitHub repository:

```bash
git clone https://github.com/khaoulaelki/TheraBot.git
```

Navigate to the project directory:

```bash
cd TheraBot
```

## 4. Install dependencies

Install the project dependencies using uv:

```bash
uv sync --locked --all-groups
```

This command creates the virtual environment and installs the dependencies defined in `pyproject.toml` and `uv.lock`.

## 5. Start the backend

Open a terminal in the project directory and run:

```bash
uv run python app.py
```

The Flask backend starts at:

```text
http://127.0.0.1:5000
```

Keep this terminal open while using the application.

On the first startup, the DialoGPT-small model may need to be downloaded from Hugging Face.

## 6. Start the frontend

Open a second terminal in the same project directory.

Run:

```bash
uv run streamlit run frontend.py
```

Streamlit displays a local URL, usually:

```text
http://localhost:8501
```

Open this URL in your web browser to access the chatbot interface.

## 7. Interact with TheraBot

1. Enter a message in the text input field.
2. Click the **Send** button.
3. Wait for the chatbot to generate a response.
4. Continue the conversation using the same input field.

TheraBot provides predefined empathetic responses for certain keywords, such as:

- Stress
- Anxious
- Sad
- Relax
- Calm down

For other messages, the application uses the DialoGPT-small model to generate a conversational response.

Previous messages are displayed in the conversation history.

## 8. Test the application

To run the automated unit tests, execute:

```bash
uv run pytest
```

The tests verify the Flask chat endpoint, including predefined responses, input validation, and chatbot error handling.

The AI model is mocked during testing, so downloading or loading the model is not necessary to execute the tests.

## 9. Stop the application

To stop the backend and frontend:

- Return to each terminal.
- Press `Ctrl + C`.

Both processes will stop.

## 10. Troubleshooting

**Dependencies are missing:**

Run:

```bash
uv sync --locked --all-groups
```

**The chatbot model cannot be downloaded:**

Check your internet connection and verify that the Hugging Face model is accessible.

**The frontend cannot connect to the backend:**

Make sure the Flask backend is running at `http://127.0.0.1:5000` before sending messages through Streamlit.

**The application is already using a port:**

Stop the process using the port or configure another available port.

---

*This tutorial describes how to run and use the TheraBot educational prototype.*