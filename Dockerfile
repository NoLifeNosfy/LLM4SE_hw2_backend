# 1. Use an official Python runtime as a parent image
FROM python:3.11-slim

# 2. Set the working directory in the container
WORKDIR /app

# 3. Copy the requirements file and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copy the rest of the application code
COPY ./app /app/app

# 5. Expose the port the app runs on
EXPOSE 8000

# 6. Define the command to run the application
#    uvicorn will run the FastAPI application instance named `app` from the file `app/main.py`
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
