# Vitriol College Guide Chatbot

An interactive web-based chatbot designed to help students explore college information, academic programs, courses, and other educational resources at Vitriol College of Higher Education.

## Features

- College information and FAQs
- Academic program information
- Course and semester information
- Student guidance and assistance
- Career guidance
- Interactive chatbot interface

## Technologies Used

- HTML
- CSS
- JavaScript
- Python
- Flask
- JSON

## Project Structure

College chatbox/
├── static/          (style.css, script.js, image.png)
├── templates/       (index.html)
├── data/            (JSON files)
├── tests/
├── app.py
├── chatbot.py
├── requirements.txt
└── README.md

## Installation and Setup

1. Clone the repository:


2. Navigate to the project folder:
cd College-Guide-Chatbot

3. Create a virtual environment:
python3 -m venv .venv

4. Activate it:
source .venv/bin/activate

5. Install dependencies:
pip install -r requirements.txt

6. Run on your computer:
python app.py

On a server, use:
gunicorn app:app

7. Run the tests:
pip install pytest
python -m pytest


Restart the app after editing any file in `data/`.

## Developer

Vitriol College Guide Chatbot,Shusam Shrestha

## License

For educational and academic purposes.
