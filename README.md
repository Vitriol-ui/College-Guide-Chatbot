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
- Gunicorn
- Docker

## Project Structure

College-Guide-Chatbot/
├── static/          (style.css, script.js, image.png)
├── templates/       (index.html)
├── data/            (JSON files)
├── tests/
├── app.py
├── chatbot.py
├── requirements.txt
├── Dockerfile
├── .dockerignore
├── .gitignore
└── README.md


## Installation and Setup

1. Clone the repository:
<<<<<<< HEAD
git clone https://github.com/Vitriol-ui/College-Guide-Chatbot.git
=======

git clone https://github.com/Vitriol-ui/College-Guide-Chatbot.git

>>>>>>> cda10ad (Update project files)

2. Navigate to the project folder:
cd College-Guide-Chatbot

3. Create a virtual environment:
python3 -m venv .venv

4. Activate it:
source .venv/bin/activate

5. Install dependencies:
pip install -r requirements.txt

6. Run on your computer:

<<<<<<< HEAD

On a production server, use Gunicorn:
=======
python app.py

On a production server, use Gunicorn:


>>>>>>> cda10ad (Update project files)
gunicorn app:app


7. Run the tests:

pip install pytest
python -m pytest
<<<<<<< HEAD
=======

>>>>>>> cda10ad (Update project files)

Restart the app after editing any file in `data/`.

## Docker Deployment

Docker can be used to package and run the chatbot in a container.

1. Build the Docker image:

docker build -t vitriol-college-chatbot .


2. Run the container:
docker run -p 8000:8000 vitriol-college-chatbot

3. Open the application in your browser:

http://localhost:8000

## Online Deployment

The application can be deployed to a cloud hosting platform that supports Python or Docker.

For production deployment:

- Use Gunicorn as the WSGI application server.
- Set the application port according to the hosting platform.
- Configure environment variables through the hosting platform when required.
- Ensure all required JSON files in the `data/` directory are included in the deployment.

## Data Management
College information, academic programs, courses, and other chatbot knowledge are stored in JSON files inside the `data/` directory.

To update college information, edit the relevant JSON file and restart the application to load the updated data.

## Developer
Vitriol College Guide Chatbot

## License
For educational and academic purposes.
