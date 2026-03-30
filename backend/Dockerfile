# Use a stable, lightweight Python base image
# '3.9-slim-buster' provides Python 3.9 on a Debian Buster base, suitable for production
FROM python:3.9-slim-buster

# Set the working directory inside the container
# All subsequent commands will be executed relative to this directory
WORKDIR /app

# Copy the requirements file into the container
COPY requirements.txt .

# Install the Python dependencies listed in requirements.txt
# '--no-cache-dir' prevents pip from storing cache, reducing image size
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code into the container
COPY app.py .

# Document that the container listens on port 5000
# This is for informational purposes; 'expose' in docker-compose.yml handles internal network exposure
EXPOSE 5000

# Command to run the Flask application
# 'python app.py' starts our Flask server
CMD ["python", "app.py"]