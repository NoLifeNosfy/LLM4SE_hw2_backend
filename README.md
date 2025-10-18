# Backend Service for Your Application

This is the backend service for the application, providing various APIs for trip planning, AI integration, and more.

## Getting Started

To get the application running, you will need to have Docker installed and configured on your system. You will also need to provide your own API keys for the various services used by this application.

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/)

### Configuration

1.  **Create your environment file.**
    This project uses a `.env` file to manage API keys and other environment variables. A template is provided for you. Copy the example file:

    ```bash
    cp .env.example .env
    ```

2.  **Edit the `.env` file.**
    Open the newly created `.env` file in a text editor and add your API keys. The application will not run without these keys.

    ```
    # .env
    SUPABASE_URL=your_supabase_url
    SUPABASE_KEY=your_supabase_key
    OPENAI_API_KEY=your_openai_key
    # ... and so on for all the keys
    ```

## Running the Application with Docker

Once your `.env` file is configured, you can build and run the application using Docker.

1.  **Build the Docker image:**
    Open a terminal in the project root directory and run the following command:

    ```bash
    docker build -t my-trip-planner-backend .
    ```

2.  **Run the Docker container:**
    After the image is built, run the container with the following command. The `--env-file` flag will load all your secret keys from the `.env` file into the container.

    ```bash
    docker run --env-file ./.env -p 8000:8000 -d my-trip-planner-backend
    ```

The application will now be running in the background and accessible at `http://localhost:8000`.
