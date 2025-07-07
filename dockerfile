# Use Python 3.12  as the base image
FROM python:3.12-slim-bullseye
# Set the working directory in the container
WORKDIR /app

COPY . .
# Install the Python dependencies
RUN pip install -e . --prefer-binary --no-cache-dir
# Set the command to run when the container starts
EXPOSE 9090
