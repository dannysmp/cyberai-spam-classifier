# Spam Classifier

This repository implements a lightweight, containerized spam detection system designed to classify user-submitted text as **SPAM** or **NOSPAM** with high reliability. The platform includes a fast ONNX-based inference backend and a user-friendly web interface that allows users to submit text and receive real-time classification results. The architecture emphasizes clarity, transparency, and traceability, making it well suited for CyberAI scenarios focused on demonstrating practical techniques for spam detection and secure text evaluation.

## 📨 1. Problem Overview

Modern communication channels such as email, messaging platforms, and web forms are continuously targeted by spam messages ranging from harmless promotional noise to highly deceptive phishing attempts. Manual review is impractical at scale, and traditional rule-based filters often fail to generalize, are easy to bypass, and require continuous maintenance.

This project addresses that challenge with a trained machine-learning classifier capable of distinguishing spam from legitimate text using a robust, data-driven approach. The system loads a pre-trained ONNX model to perform fast inference and returns the predicted label, its associated confidence score, and the full class-level probability distribution for complete transparency and auditability.

Through this workflow, the system can:

- Interpret free-form user text and determine whether it corresponds to spam.
- Produce a prediction (`SPAM` or `NOSPAM`) accompanied by its confidence score.
- Provide a complete class-level probability distribution for explainability.
- Integrate seamlessly with a web UI for real-time human interaction.

The spam classifier provides a practical and reliable foundation for automated spam filtering across communication pipelines, text-processing workflows, security monitoring, and CyberAI experimentation.

## 🎯 2. Project Purpose

The primary goal of this project is to provide a clean, transparent, and deployment-ready architecture for machine-learning-based spam detection. The system emphasizes reproducibility, traceability, and reliability through a containerized backend and a lightweight, user-friendly frontend.

### Core Objectives

- **Reliable Inference Pipeline:** Deliver a fast and stable ONNX Runtime inference process that ensures consistent predictions across environments.
- **Model Transparency:** Expose not only the predicted class but also its confidence score and full class-level probability distribution to support clear, interpretable results.
- **Robust API Design:** Provide a well-structured FastAPI backend that can be consumed seamlessly by the UI or any external application.
- **Seamless Frontend Integration:** Deliver an intuitive Streamlit interface that enables real-time interaction with the classifier and supports visualization of previous predictions.
- **Scalable Architecture:** Deliver the solution as a containerized microservice supporting Web API deployments for seamless integration with the UI and external applications.

Together, these principles define a robust, transparent, and deployment-ready foundation for implementing reliable spam detection systems that ensure consistent behavior, full interpretability, and seamless integration across applications and environments.

## 📂 3. Project Structure

The repository is organized as follows:

```
📦 cyberai-spam-classifier
├── 📄 .gitattributes                              # Git attribute and text handling rules
├── 📄 .gitignore                                  # Ignore rule definitions for Git
├── 📂 .github/workflows                           # CI/CD automation workflows
│   └── 📄 main_pipeline.yml                       # CI/CD workflow triggered on push to main
├── 📄 README.md                                   # Main repository documentation
├── 📂 spam-classification-service                 # Application for spam classification
│   ├── 📄 .env                                    # Example environment configuration file
│   ├── 📄 Dockerfile                              # Dockerfile for spam classification service
│   ├── 📄 README.md                               # Service documentation
│   ├── 📄 app.py                                  # Core application logic
│   ├── 📄 example_request.json                    # Example input to simulate API call
│   ├── 📄 requirements.txt                        # Python dependencies
│   ├── 📂 images                                  # Visual assets used in documentation
│   │   └── 📄 ui_spam_classifier_evidence.png     # Evidence of the spam classifier running within the web-based UI
│   └── 📂 tests                                   # Unit tests for spam classification service
│       └── 📄 test_spam-classification.py         # Unit test suite for validating service logic and behavior
├── 📂 ui-service                                  # Streamlit web interface for the Spam Classifier
│   ├── 📄 .env                                    # Example environment configuration file
│   ├── 📄 Dockerfile                              # Dockerfile for UI service
│   ├── 📄 README.md                               # Service documentation
│   ├── 📄 app.py                                  # Streamlit application logic
│   └── 📄 requirements.txt                        # Python dependencies for the UI
├── 📂 docs                                        # Documentation assets
│   └── 📂 aws-configuration                       # AWS configuration and changelog
│       ├── 📄 README.md                           # AWS configuration document
│       └── 📄 CHANGELOG.md                        # Log of document changes and version updates
└── 📂 notebooks                                   # Jupyter notebooks used for exploration, experimentation, and model development
    └── 📄 spam_classification_model.ipynb         # Notebook for the spam classification model
```

- `README.md`: Main repository documentation providing an overview of the system, architecture, and deployment process.
- `.github/workflows`: Contains the CI/CD automation workflows responsible for testing, building, and deploying both backend and frontend services to AWS.
- `docs`: Centralized documentation resources covering the overall system design, AWS deployment configuration, CI/CD pipeline documentation, and version changelogs.
- `notebooks`: Contains the Jupyter notebook documenting the full model-development workflow, including dataset exploration, preprocessing, model training, evaluation, ONNX export, and inference-consistency validation.
- `spam-classification-service`: Backend service implementing the spam classifier, exposing prediction and health endpoints.
- `ui-service`: Streamlit-based frontend interface that enables users to submit text, view predictions, inspect confidence scores and probability distributions, and review the prediction history.

## 💻 4. Services Overview

### 4.1 Spam Classification Service
**[`spam-classification-service`](./spam-classification-service)**

The spam classification service is a Python-based backend that hosts the ONNX machine-learning model responsible for classifying user-submitted text as **SPAM** or **NOSPAM**. It provides a clean FastAPI interface that delivers fast and consistent inference, returning the predicted label, its associated confidence score, and the full class-level probability distribution.

The service provides:

- **Prediction Processing:** Receives free-form text, preprocesses it, computes ONNX Runtime inference, and returns structured JSON output.
- **Health Monitoring:** Includes a lightweight health-check endpoint to validate service availability and readiness for upstream consumers such as the UI Service.

Its modular and containerized design ensures seamless integration with external applications, security monitoring pipelines, or any CyberAI demonstration requiring reliable text-classification capabilities.

### 4.2 UI Service
**[`ui-service`](./ui-service)**

The UI Service is a lightweight Streamlit-based web interface that enables direct interaction with the Spam Classifier. It provides a simple, responsive layout where users can submit text, view classification results in real time, inspect confidence scores and full probability distributions, and review their prediction history during a session.

The frontend automatically connects to the backend service, checks its health status, displays results as soon as predictions are returned, and provides a reset functionality to start new predictions. It serves as the main user-facing layer of the system, offering a clean and intuitive interaction model for spam detection tasks.

Together, these services deliver a cohesive, containerized spam-classification system that combines fast model inference with a transparent and user-friendly interface, enabling reliable and interpretable text-analysis workflows.

## 🔧 5. Technologies

- **Python:** Core application logic and preprocessing pipeline.
- **FastAPI:** Backend framework providing the spam classification API.
- **Streamlit:** Frontend framework powering the web-based interface for text submission and prediction visualization.
- **ONNX Runtime:** High-performance inference engine used to execute the exported spam-classification model.
- **Pytest:** Ensures service reliability through automated validation of prediction structure, probability coherence, and input handling.
- **Docker:** Containerization layer for portability, reproducibility, and consistent runtime environments.
- `curl` or any other API testing tool (e.g., Postman) for endpoint validation.

## ✅ 6. Requirements

- **Docker** installed locally to build and run all containers.
- **Internet connection** for image builds and dependency downloads.
- A pre-trained **ONNX spam classification model**, stored locally in the `model/` directory.
- **ONNX Runtime** as the inference engine for high-performance model execution.
- The `spam-classification-service` must be running and reachable (`http://localhost:8000` by default) before launching the UI.
- Environment variables are configured through `.env` files to ensure modular, environment-specific deployment:
  - `BACKEND_BASE_URL` — Base URL of the backend API used by the UI to communicate with the `spam-classification-service`.
  - `BACKEND_PORT` — Port for the spam classification service (`8000` by default).
  - `FRONTEND_BASE_URL` — Base URL of the allowed origin of the `ui-service` authorized to interact with the backend.
  - `STREAMLIT_SERVER_PORT` — Port for the Streamlit UI service (`8501` by default).
  - `STREAMLIT_SERVER_ADDRESS` — Network interface for Streamlit to listen on (`0.0.0.0` for Docker deployments).

## ⚙️ 7. Steps to Build and Run the System

### 7.1 Clone the Repository

Clone the repository to your local machine:

```bash
git clone https://github.com/dannysmp/cyberai-spam-classifier.git

cd cyberai-spam-classifier
```

### 7.2 Build and Run Services

Each service runs in its own Docker container. Build and start them sequentially as follows:

#### 7.2.1 Spam Classification Service

```bash
cd spam-classification-service

docker build -t spam-classification-service .

docker run -p 8000:8000 --env-file ./.env spam-classification-service
```

#### 7.2.2 UI Service

```bash
cd ../ui-service

docker build -t ui-service .

docker run -p 8501:8501 --env-file ./.env ui-service
```

> ⚠️ **Important**: Ensure that the backend (`spam-classification-service`) is running and reachable before launching the UI (`ui-service`). The frontend depends on it to predictions and display classification results correctly.

### 7.3 Access the Interfaces

Once both containers are running, you can interact with the system through the following endpoints:

| Service                      | Endpoint URL                                        |
|------------------------------|-----------------------------------------------------|
| UI Service                   | [`http://localhost:8501`](http://localhost:8501)    |
| Spam Classification Service     | [`http://localhost:8000`](http://localhost:8000)    |

### 7.4 Test the System

Once the backend container is running, interaction with the spam classifier may occur through direct API calls or via the web-based UI.

The backend exposes a `/predict` endpoint that receives user-provided text and returns:

- The predicted label (`SPAM` or `NOSPAM`).
- The confidence score associated with the predicted class.
- The full class-level probability distribution.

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

#### Web UI Interaction

The system also provides integration with the `ui-service`, a Streamlit-based interface that enables interactive interaction with the classifier. Users can input text, receive predictions in real time, inspect confidence scores, analyze full class-level probability distributions, and review their prediction history.

The screenshot below shows the spam classifier running through the UI, illustrating how users submit text and immediately receive classification feedback:

![Web UI Spam Classifier](./spam-classification-service/images/ui_spam_classifier_evidence.png)

## ❗ 8. Common Errors & Troubleshooting

When deploying or interacting with the system, you may encounter common issues. Below are the most frequent errors and their recommended resolutions.

### 8.1 Container Name Already In Use

This occurs when a container with the same name is already running or has not been properly removed.

**Solution:**

Manually remove the existing container and bring the system down cleanly:

```bash
docker rm -f <container-name>
```

Replace `<container-name>` with the actual container ID or name, which can be retrieved using `docker ps -a`.

### 8.2 Environment Variables Not Found

If the application fails to start, verify that each service has a `.env` file properly configured.

**Solution:**

Ensure that the `.env` file contains the required variables.

```bash
# Backend
FRONTEND_BASE_URL=http://localhost:8501
BACKEND_PORT=8000

# Frontend
BACKEND_BASE_URL=http://localhost:8000
STREAMLIT_SERVER_PORT=8501
STREAMLIT_SERVER_ADDRESS=0.0.0.0
```

Pass the file at runtime using:

```bash
--env-file ./.env
```

### 8.3 Port Already In Use

If a port such as `8000` or `8501` is already in use, the services will fail to bind to those ports.

**Solution:**

Identify the process using the port and stop it:

```bash
lsof -i :8000

kill <PID>
```

### 8.4 AWS, API, or Network Access Issues

The system requires stable internet connectivity to communicate with AWS services. If connectivity is unavailable or restricted, the classifier may fail to generate predictions or CI/CD builds may fail.

**Common symptoms:**

- `FileNotFoundError` during CI execution.
- `403 Access Denied` or `Unable to locate credentials` errors.
- Timeout issues when performing `docker pull` or `docker push`.

**Solution:**

- Verify that all required GitHub repository secrets are properly configured (e.g., `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION`).
- Ensure IAM users, roles, and policies are correctly attached and scoped for both GitHub Actions and EC2 roles.
- Confirm that your EC2 instance has outbound internet access and DNS resolution enabled.
- If using GitHub Actions, verify that the S3 paths and filenames in workflows match exactly with the actual bucket structure.

You can test AWS CLI access locally using:

```bash
aws s3 ls s3://your-bucket-name/
```

For CI troubleshooting, inspect credentials and current identity:

```bash
printenv | grep AWS

aws sts get-caller-identity
```

## 🔄 9. CI/CD Pipeline (GitHub Actions)

This repository includes a fully automated CI/CD pipeline powered by **GitHub Actions**, ensuring reliable validation, deployment, and synchronization of both backend and frontend services.

### 9.1 Workflow Triggers

The workflow is defined in the `.github/workflows/` directory and executes automatically on every push to the `main` branch.

It performs the following stages:

1. Executes all unit tests for the `spam-classification-service` to validate prediction correctness, response structure, probability coherence, and input-handling reliability.
2. Builds Docker images for both the `spam-classification-service` and the `ui-service`.
3. Pushes the latest images to Amazon Elastic Container Registry (ECR) under the `latest` tag.
4. Connects securely to the target AWS EC2 instance and deploys both containers via Docker.
5. Injects all required environment variables at runtime from GitHub Secrets, ensuring secure and consistent configuration across environments. These include credentials, ports, hostnames, and service URLs for both backend and frontend.
   Examples: `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_REGION`, `EC2_HOST`, `EC2_USER`, `EC2_SSH_KEY`, `BACKEND_PORT`, `FRONTEND_PORT`, and `S3_BUCKET`.
6. The backend container runs as a FastAPI application exposing `/health`, and `/predict` endpoints, while the frontend Streamlit interface using environment-defined variables.
7. Logs are printed to the CI console, and any failure triggers an automatic stop and cleanup of previous containers.

### 9.2 Pipeline Guarantees

This CI/CD pipeline provides the following guarantees:

- Reliable, reproducible deployments for both backend and frontend services.
- Secure integration with AWS using **GitHub Secrets** and IAM roles.
- Verified Docker builds ensuring consistent behavior and compatibility across services.
- Automated validation of service health and endpoint availability before deployment.
- Transparent and traceable logs directly visible in the GitHub Actions console.
- Automatic cleanup of old containers and image layers to maintain a clean EC2 environment.

CI/CD workflow definition:
- [`.github/workflows/main_pipeline.yml`](./.github/workflows/main_pipeline.yml)

## ☁️ 10. AWS Infrastructure Configuration

**[`docs/aws-configuration`](./docs/aws-configuration)**

To enable seamless deployment and automation, this project integrates directly with **AWS services** for container management, image storage, and runtime execution. All cloud resources are securely configured to operate with GitHub Actions using encrypted secrets and scoped IAM roles.

All provisioning details and configuration steps are described in this document, which outlines the setup of the following AWS components that support continuous integration, secure deployment, and runtime operations:

- **S3 Bucket:** Serves as centralized storage for configuration assets, logs, and artifacts required during CI/CD execution.
- **IAM Configuration:** Defines the identity and access control setup, including GitHub Actions credentials, scoped policies for S3 and ECR, and the EC2 instance role used during deployments.
- **ECR Repository:** Hosts versioned Docker images for both backend (`spam-classification-service`) and frontend (`ui-service`). This enables automated builds, secure image distribution, and reliable rollback capabilities.
- **EC2 Instance:** Acts as the runtime environment for all deployed services. Docker is installed to support containerized execution and service-level isolation within the production environment.

The configuration guide also documents key operational best practices, such as:

- Enabling versioning and access control for S3 buckets.
- Applying SSH hardening and security group restrictions for EC2 access.
- Installing and configuring Docker with non-root permissions.
- Recommending IAM security patterns, including GitHub OIDC federation.

This infrastructure setup ensures secure, scalable, and fully automated deployments that integrate seamlessly with the CI/CD pipeline and AWS ecosystem.

You can access the full documentation and change history here:

- [`docs/aws-configuration/README.md`](./docs/aws-configuration/README.md)
- [`docs/aws-configuration/CHANGELOG.md`](./docs/aws-configuration/CHANGELOG.md)

## 🤖 11. Spam Classification Model

**[`spam_classification_model.ipynb`](./notebooks/spam_classification_model.ipynb)**

This notebook documents the complete workflow used to build, train, and evaluate the **Spam Classification Model**. It serves as a reference for the full machine-learning pipeline behind the ONNX model deployed in the `spam-classification-service`, including dataset exploration, text preprocessing, model training and validation, ONNX export, and consistency checks between Python model and the ONNX Runtime inference.

The notebook provides a clear and reproducible reference for understanding how the Spam Classifier was developed and validated.

You can access the complete notebook here:

- [`notebooks/spam_classification_model.ipynb`](./notebooks/spam_classification_model.ipynb)

## 📦 12. Notes

- The system operates as a fully containerized spam classification platform integrating both backend and frontend services, for inference and user interaction. All predictions are produced using a pre-trained ONNX model, ensuring consistency, reproducibility, and transparency across environments.
- The backend (`spam-classification-service`) performs ONNX Runtime inference to classify user-submitted text as **SPAM** or **NOSPAM**, returning the predicted label, its confidence score, and the full class-level probability distribution. The service also exposes a health-check endpoint for monitoring and orchestration.
- The frontend (`ui-service`) provides an interactive web interface built with Streamlit. It enables users to submit text, view predictions in real time, inspect confidence scores and probability distributions, and review the prediction history without storing any user data locally.
- Both services communicate through REST endpoints for prediction and health monitoring, with the frontend relying on environment variables for correct backend routing.
- Operational and security considerations:
  - The environment variable `FRONTEND_BASE_URL` must be defined in a `.env` file to enable CORS validation in the backend.
  - The environment variables `BACKEND_BASE_URL`, `STREAMLIT_SERVER_PORT`, and `STREAMLIT_SERVER_ADDRESS` must be configured for proper frontend connectivity.
  - No secrets are embedded in the container image. Always provide credentials securely through environment variables.
  - The container runs as a non-root user to minimize risk exposure.
  - Model files located under `model/` should be mounted read-only in production environments.
  - Frontend deployments should be secured behind HTTPS using a reverse proxy (e.g., NGINX or Traefik) and restricted network access.
- Comprehensive automated tests validate all functional layers of the system, ensuring correct response structure, probability coherence, input validation, and reliable health reporting.

Together, these safeguards guarantee that the system operates consistently, securely, and in full alignment with its model-based design.

## 📬 13. Contact

- **Danny Martinez**
   - **Email**: danny.martinez@u.icesi.edu.co, stevenmartinez880@gmail.com