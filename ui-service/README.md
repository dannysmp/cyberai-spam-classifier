# UI Service

A lightweight, containerized Streamlit application that provides a clean and responsive web interface for the Spam Classifier. It connects directly to the backend [`spam-classification-service`](../spam-classification-service), enabling users to submit free-form text and receive real-time spam classification results. The UI is designed for clarity and usability, maintaining session state, displaying model outputs, and performing real-time health checks on the backend service.


## ✅ 1. Requirements

- **Docker** installed locally.
- **Internet connection** for image builds and dependency downloads.
- The `spam-classification-service` must be running and reachable (`http://localhost:8000` by default).
- Environment variables configured through a `.env` file:
  - `BACKEND_BASE_URL` providing the base URL of the backend API used to communicate with the `spam-classification-service`.
  - `STREAMLIT_SERVER_PORT` defining the port for the Streamlit application (`8501` by default).
  - `STREAMLIT_SERVER_ADDRESS` defining the network interface for Streamlit to listen on (`0.0.0.0` for Docker deployments).

## ⚙️ 2. Deployment with Docker

### 2.1 Clone the Repository

Clone the repository to your local machine:

```bash
git clone https://github.com/dannysmp/cyberai-spam-classifier.git

cd cyberai-spam-classifier/ui-service
```

### 2.2 Build the Docker Image

In the directory `ui-service`, run the following command to build the Docker image:

```bash
docker build -t ui-service .
```

This command builds a reproducible container image named `ui-service` using the local Dockerfile. All required Python dependencies are installed via `requirements.txt`.

Build time may vary depending on system resources and internet speed.

### 2.3 Run the Docker Container

After building the image, run the container and expose the interface on port `8501`:

```bash
docker run -p 8501:8501 --env-file ./.env ui-service
```

The application will be available at: [`http://localhost:8501`](http://localhost:8501)

## 💻 3. Application Features

The UI provides a clean and minimal interface that allows users to submit text and receive real-time spam classification results. It offers a user-friendly layout that displays the model prediction, its confidence score, the full class-level probability distribution, a history of recent predictions, and system messages in real time.

From startup, the interface automatically connects to the backend, performs health checks, and ensures stable communication through a real-time health monitoring loop.

### Core Features

- **Spam Classification Interface:** Allows users to input free-form text and receive a classification result (`SPAM` or `NOSPAM`), along with the model confidence score and the full class-level probability distribution.
- **Session State Management:** Preserves interaction state across user actions, ensuring that the latest prediction, health status, and interface elements remain consistently rendered.
- **Health Monitoring:** Periodically checks the status of the backend `spam-classification-service` and displays connection status indicators.
- **Automatic Refresh:** Updates interface elements to ensure synchronization with backend availability checks.
- **Reset Capability:** Allows users to clear the input field and reset interface state for a new prediction.

### Backend Communication

All frontend interactions are processed through the following backend endpoints:

- `GET /health` – Verifies that the backend service is running and reachable.
- `POST /predict` – Sends the user-provided text to the backend and returns the spam classification result, the model confidence score, and the full class-level probability distribution.

## 📁 4. Project Structure

The service directory is organized as follows:

```
📂 ui-service                                 # Streamlit web interface for the Spam Classifier
├── 📄 .env                                   # Example environment configuration file
├── 📄 Dockerfile                             # Dockerfile for UI service
├── 📄 README.md                              # Service documentation
├── 📄 app.py                                 # Streamlit application logic
└── 📄 requirements.txt                       # Python dependencies for the UI
```

## 🔄 5. CI/CD Integration

This service is automatically validated, built, and deployed through GitHub Actions using a single workflow:

- The pipeline defined in `.github/workflows/main_pipeline.yml` runs on every push to the `main` branch.
- It performs the following stages:
  1. Executes unit tests for the `spam-classification-service`.
  2. Builds Docker images for both services and pushes them to Amazon ECR.
  3. Connects securely to the target AWS EC2 instance and deploys both services via Docker.
- During deployment, the workflow injects all required environment variables from the repository’s GitHub Secrets, ensuring secure and consistent configuration across environments. These include credentials, ports, hostnames, and service URLs required by both the backend and the UI.
  Examples: `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION`, `EC2_HOST`, `EC2_USER`, `EC2_SSH_KEY`, `BACKEND_PORT`, `FRONTEND_PORT`, and `S3_BUCKET`.
- Both the `spam-classification-service` and `ui-service` containers are built and deployed using the latest image tag from Amazon ECR, ensuring each deployment reflects the most recent validated build.
- The frontend container listens on the configured frontend port (`8501` by default) and communicates with the backend through the `BACKEND_BASE_URL` defined in the GitHub Secrets.
- Logs from the deployment process are printed to the CI console, and any failure triggers an automatic stop and cleanup of previous containers.

CI/CD workflow definition:  
- [`.github/workflows/main_pipeline.yml`](../.github/workflows/main_pipeline.yml)

## 📦 6. Notes

- This frontend assumes the `spam-classification-service` backend is accessible at `localhost` during local development. For cloud or production deployments, configure environment-based proxies or a reverse proxy (e.g., NGINX or Traefik) to correctly route API requests.
- Ensure the `spam-classification-service` container is running and reachable before launching the UI, as all interactions depend on it.
- The interface is reactive and supports automatic refresh, real-time connection checks, and session state management, ensuring a smooth prediction experience.
- Data persistence is handled exclusively by the backend. The UI only displays predictions and does not store user data.

Together, these safeguards guarantee that the system operates consistently, securely, and in full alignment with its model-based design.

## 📬 7. Contact

- **Danny Martinez**
   - **Email**: danny.martinez@u.icesi.edu.co, stevenmartinez880@gmail.com