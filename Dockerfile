# Use an official Python runtime as a parent image
FROM python:3.9

# Set the working directory to /app
WORKDIR /app

# Copy the current directory contents into the container at /app
COPY . /app

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# The application runs on port 7860 within the container
EXPOSE 7860

# Define the command to run your app
# Gunicorn is a production-grade WSGI server
CMD ["gunicorn", "--bind", "0.0.0.0:7860", "app:app"]