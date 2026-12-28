# TheraBot – AI Chatbot Prototype

## 1. Overview

TheraBot is an educational AI chatbot prototype built with Python. It uses a conversational transformer model to generate responses and provides a web interface for interaction.

This project is not a medical service or a substitute for professional mental health support.

## 2. Technologies

- Python 3.13+
- uv – Dependency and build management
- Flask – Backend REST API
- Streamlit – Frontend interface
- Transformers – Pre-trained conversational model
- PyTorch – Deep learning framework
- Requests – HTTP communication
- Pytest – Automated testing
- Ruff – Static code analysis and code formatting
- pre-commit – Automated code quality checks before commits
- pdoc – Python API reference documentation generator
- Gunicorn – Production WSGI server for the Flask backend
- Docker – Containerization
- Docker Compose – Multi-container orchestration

## 3. Project Structure

```text
TheraBot/
├── app.py
├── chatbot.py
├── frontend.py
├── tests/
│   └── test_app.py
├── docs/
│   └── reference/
├── Dockerfile.backend
├── Dockerfile.frontend
├── docker-compose.yml
├── .dockerignore
├── pyproject.toml
├── requirements.txt
├── uv.lock
├── .pre-commit-config.yaml
├── LICENSE
├── README.md
└── .gitignore
```

## 4. Installation

Install [uv](https://docs.astral.sh/uv/), then clone the repository:

```bash
git clone https://github.com/khaoulaelki/TheraBot.git
cd TheraBot
```

Install the project dependencies using the lockfile:

```bash
uv sync --locked --all-groups
```

## 5. Build

Build the source distribution and Python Wheel:

```bash
uv build
```

The generated files are available in the `dist/` directory.

## 6. Testing

Run the automated tests with:

```bash
uv run pytest
```

The tests verify the Flask chat endpoint, including:

- Predefined empathetic responses.
- Default chatbot responses.
- Empty message validation.
- Invalid request validation.
- Chatbot failure handling.

The AI model is mocked in the tests to avoid loading it during test execution.

## 7. Code Verification

Check the Python source files for syntax errors:

```bash
uv run python -m compileall -q app.py chatbot.py frontend.py
```

## 8. Static Code Analysis

TheraBot uses [Ruff](https://docs.astral.sh/ruff/) for static code analysis and code formatting.

### Configuration

Ruff is configured in `pyproject.toml`:

- Line length: 88 characters.
- Target Python version: 3.13.
- Enabled linting rules: E, F, I and B.

### Run static analysis

Check the source code for linting issues:

```bash
uv run ruff check .
```

### Check code formatting

Verify that the source files follow the configured formatting rules:

```bash
uv run ruff format --check .
```

### Automatically fix issues

Automatically fix supported linting issues and format the source files:

```bash
uv run ruff check . --fix
uv run ruff format .
```

## 9. Pre-commit Hooks

TheraBot uses [pre-commit](https://pre-commit.com/) to automatically run code quality checks before each Git commit.

### Configuration

The hooks are configured in `.pre-commit-config.yaml`.

The configuration includes:

- Ruff: checks code quality and automatically fixes supported issues.
- Ruff Format: formats Python source files.

### Installation

Install the development dependencies:

```bash
uv sync --locked --all-groups
```

Install the Git hooks:

```bash
uv run pre-commit install
```

### Run hooks manually

Run the hooks on all tracked files:

```bash
uv run pre-commit run --all-files
```

## 10. Logging

TheraBot uses Python's built-in `logging` module to record relevant application events and errors.

The logging configuration is defined in `app.py`. Log messages include timestamps, logger names, severity levels, and descriptions of application events.

### Logging levels

The application uses the following logging levels:

- **DEBUG**: Records internal application events, such as selecting a predefined response or calling the chatbot model.
- **INFO**: Records normal application events, such as backend startup and incoming chat requests.
- **WARNING**: Reports unexpected but recoverable situations, such as invalid or empty user messages and empty chatbot responses.
- **ERROR**: Records chatbot response generation failures, including exception details.
- **CRITICAL**: Reports critical backend startup failures.

### View logs

Logs are displayed in the console when the backend is running:

```bash
uv run python app.py
```

The application uses Python's standard logging module and does not require an additional logging dependency.

## 11. Reference Documentation

TheraBot uses [pdoc](https://pdoc.dev/) to generate API reference documentation from Python docstrings.

### Generate the documentation

Run:

```bash
uv run pdoc --output-dir docs/reference app chatbot frontend
```

The generated HTML documentation is stored in:

```text
docs/reference/
```

Open the generated `index.html` file in a browser to browse the API documentation.

### Documentation source

The documentation is generated from the docstrings and documented Python modules in the project.

## 12. Run the Application Locally

Start the Flask backend:

```bash
uv run python app.py
```

In a second terminal, start the Streamlit frontend:

```bash
uv run streamlit run frontend.py
```

Open the local URL displayed by Streamlit in your browser.

The first chatbot startup may require an internet connection to download the pre-trained DialoGPT-small model.

## 13. Dependency Management

- `pyproject.toml`: project metadata and dependencies.
- `uv.lock`: exact resolved dependency versions.
- `uv sync --locked --all-groups`: reproducible dependency installation, including development dependencies.
- `uv build`: package generation.

## 14. Run TheraBot with Docker Compose

### Prerequisites

- Docker Desktop installed and running.
- Docker Compose available.

### Architecture

TheraBot uses two Docker containers:

- **Backend:** Flask REST API served by Gunicorn on port `5000`.
- **Frontend:** Streamlit application on port `8501`.

Docker Compose creates an internal network that allows the frontend to communicate with the backend using its service name (`backend`).

The backend uses a named Docker volume (`model-cache`) to persist the downloaded Hugging Face model, avoiding repeated downloads when the containers are restarted.

### Build and Run

Clone the repository:

```bash
git clone https://github.com/khaoulaelki/TheraBot.git
cd TheraBot
```

Build the Docker images:

```bash
docker compose build
```

Start the application:

```bash
docker compose up -d
```

Check the container status:

```bash
docker compose ps
```

Both containers should be running:

- Backend API: http://localhost:5000
- Frontend: http://localhost:8501

Open the frontend in your browser:

http://localhost:8501

### Useful Docker Commands

Check running containers:

```bash
docker compose ps
```

View logs from both services:

```bash
docker compose logs
```

View backend logs:

```bash
docker compose logs backend
```

View frontend logs:

```bash
docker compose logs frontend
```

Stop the application:

```bash
docker compose down
```

Stop the application and remove the model cache:

```bash
docker compose down -v
```

**Note:** The first backend startup downloads the DialoGPT-small model from Hugging Face. Internet access is required for the initial download. The named Docker volume preserves the model cache across container restarts unless it is explicitly removed.