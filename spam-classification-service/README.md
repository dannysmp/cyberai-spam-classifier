# Spam Classification Service

A containerized Python application that provides a fast and production-ready backend for spam detection. The service processes user-provided text and determines whether the content should be classified as **SPAM** or **NOSPAM**, returning the predicted label, its confidence score, and the full class-level probability distribution for complete interpretability.

## ✅ 1. Requirements

- **Docker** installed locally.
- **Internet connection** for image builds and dependency downloads.
- A pre-trained **ONNX spam classification model**, stored locally in the `model/` directory.
- **ONNX Runtime** as the inference engine for high-performance model execution.
- `curl` or any other API testing tool (e.g., Postman) for endpoint validation.
- Environment variables configured through a `.env` file:
  - `FRONTEND_BASE_URL` providing the allowed origin of the `ui-service` authorized to interact with the backend.
  - `BACKEND_PORT` defining the port of the backend (`8000` by default).

## ⚙️ 2. Deployment with Docker

### 2.1 Clone the Repository

Clone the repository to your local machine:

```bash
git clone https://github.com/dannysmp/cyberai-spam-classifier.git

cd cyberai-spam-classifier/spam-classification-service
```

### 2.2 Build the Docker Image

In the directory `spam-classification-service`, run the following command to build the Docker image:

```bash
docker build -t spam-classification-service .
```

This command builds a reproducible container image named `spam-classification-service` using the local Dockerfile. All required Python dependencies are installed via `requirements.txt`.

Build time may vary depending on system resources and internet speed.

### 2.3 Run the Docker Container

After building the image, you can run the Docker container with the following command:

```bash
docker run -p 8000:8000 --env-file ./.env spam-classification-service
```

The service will be available at: [`http://localhost:8000`](http://localhost:8000)

## 💻 3. API Usage

### 3.1 Endpoint

The service exposes the following endpoint for submitting text and obtaining a spam classification prediction:

```
POST /predict
```

### 3.2 Test the API

Once the container is running, you can make a request to the `/predict` endpoint. The service expects a `POST` request with JSON data containing the text to classify.

**Request Format:**

- Method: `POST`
- Content-Type: `application/json`
- Body:
  - `text`: A string containing the text to evaluate for spam.

**Example Request:**

Create a JSON file (e.g., `example_request.json`) with the following content:

```json
{
  "text": "Congratulations! You have won a free prize. Click here to claim it."
}
```

Then, use curl or Postman to send a request to the FastAPI service:

```bash
curl -X POST http://localhost:8000/predict -H "Content-Type: application/json" -d @example_request.json
```

**Example Response:**

The response will be returned in JSON format, including the predicted spam classification, the confidence score for the predicted label, and the full class-level probability distribution:

```json
{
  "label": "SPAM",
  "score": 0.9996867179870605,
  "probabilities": {
    "NOSPAM": 0.00031326382304541767,
    "SPAM": 0.9996867179870605
  }
}
```

- The `label` provides the final prediction (`SPAM` or `NOSPAM`),
- The `score` reflects the model’s confidence in the predicted class,
- The `probabilities` dictionary enumerates the confidence values for each class.

Additionally, the following screenshot shows the spam classifier integrated with the `ui-service`, demonstrating a full web-based workflow where users submit text and receive real-time spam classification results:

![Web UI Spam Classifier](./images/ui_spam_classifier_evidence.png)

## 📂 4. Project Structure

The service directory is organized as follows:

```
📂 spam-classification-service                # Application for spam classification
├── 📄 .env                                   # Example environment configuration file
├── 📄 Dockerfile                             # Dockerfile for spam classification service
├── 📄 README.md                              # Service documentation
├── 📄 app.py                                 # Core application logic
├── 📄 example_request.json                   # Example input to simulate API call
├── 📄 requirements.txt                       # Python dependencies
├── 📂 images                                 # Visual assets used in documentation
│   └── 📄 ui_spam_classifier_evidence.png    # Evidence of the spam classifier running within the web-based UI
└── 📂 tests                                  # Unit tests for spam classification service
    └── 📄 test_spam-classification.py        # Unit test suite for validating service logic and behavior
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
- The backend container runs as a FastAPI application on the configured backend port, exposing the `/health` and `/predict` endpoints used by the frontend.
- Logs from the deployment process are printed to the CI console, and any failure triggers an automatic stop and cleanup of previous containers.

CI/CD workflow definition:  
- [`.github/workflows/main_pipeline.yml`](../.github/workflows/main_pipeline.yml)

## 📦 6. Notes

- All predictions are executed inside the container and returned as structured JSON objects containing the fields `label`, `score`, and `probabilities`.
- Operational and security considerations:
  - No secrets are embedded in the container image. Always provide credentials securely through environment variables.
  - The container runs as a non-root user to minimize risk exposure.
  - Model files located under `model/` should be mounted read-only in production environments.
- Comprehensive automated tests validate all functional layers of the service, ensuring stable and predictable behavior:
  - `tests/test_spam-classification.py` verifies that the service returns well-structured prediction responses with the required fields, ensures that probability values remain normalized and coherent with the reported confidence score, and confirms that malformed or empty inputs are correctly rejected through strict validation.
- The service uses a single in-memory ONNX Runtime session, ensuring efficient inference and preventing redundant model loading.
- The tokenizer and preprocessing pipeline are loaded once at startup, guaranteeing consistent behavior across all requests.
- The service is designed to integrate seamlessly with the `ui-service`, which interacts with the backend to display the predicted classification, confidence score, full class-level probability distribution, and prediction history.

Together, these safeguards guarantee that the system operates consistently, securely, and in full alignment with its model-based design.

## 📬 7. Contact

- **Danny Martinez**
   - **Email**: danny.martinez@u.icesi.edu.co, stevenmartinez880@gmail.com