# JobPilot MVP — Fixed Windows Launcher

## Recommended Python version

Python 3.12 or Python 3.13 is recommended.

Python 3.14 may be too new for one or more dependencies.

## Start the application

1. Extract the ZIP file completely.
2. Open the extracted `jobpilot_mvp_fixed` folder.
3. Double-click `start_windows.bat`.
4. Keep the black Command Prompt window open.
5. Open `http://127.0.0.1:8000`.

If installation fails, the launcher will stay open and display the actual error.

## Manual startup

Open Command Prompt in the project folder and run:

    python -m venv .venv
    .venv\Scripts\activate
    python -m pip install -r requirements.txt
    python -m uvicorn app:app --host 127.0.0.1 --port 8000

Your data is stored locally in `jobpilot.db`.
