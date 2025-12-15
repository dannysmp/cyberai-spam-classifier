"""
Spam Classification Service
==========================================

Overview
--------
Lightweight text classification service built on FastAPI and a
pre-trained transformer model exported to ONNX format. The application
exposes a simple HTTP interface that identifies whether an input message
is SPAM or NONSPAM based on learned patterns in the underlying model.

Scope
-----
1) Accept short free-text inputs (SMS, email fragments, chat messages).
2) Produce:
   - predicted label (SPAM or NONSPAM)
   - confidence score for the predicted class
   - class probability distribution
3) Provide a liveness endpoint suitable for health checks.

Design Principles
-----------------
- Model and configuration resolved at startup for efficient inference
- Stateless request handling suitable for scalable deployments
- Pydantic schemas ensure strict request and response validation
- A single classifier instance is kept in memory to avoid repeated
  model loading overhead
- Clear separation between configuration, schemas, model wrapper,
  API routes, and application startup

Runtime Contract
----------------
The service exposes two primary endpoints:

- GET /health
    Returns a minimal payload confirming service availability.

- POST /predict
    Accepts a JSON object:
        { "text": "<message to classify>" }
    Returns:
        - label (str)
        - score (float)
        - probabilities (dict[str, float])

Usage
-----
    python app.py
"""

# -----------------------------------------------------------------------------
# Libraries
# -----------------------------------------------------------------------------

# Standard libraries
from typing import Dict, Tuple                                               # Type hints for probability mappings and prediction outputs
import os                                                                    # Environment variable access for runtime configuration

# Third-party libraries
import torch                                                                 # PyTorch tensor operations used for softmax on ONNX outputs
import onnxruntime as rt                                                     # ONNX Runtime for running the exported classification model
from fastapi import FastAPI                                                  # Web framework for building the HTTP API
from fastapi.middleware.cors import CORSMiddleware                           # CORS middleware to allow cross-origin requests
from pydantic import BaseModel, Field, ConfigDict                            # Data validation and structured request and response models
from transformers import AutoTokenizer                                       # Hugging Face tokenizer for text preprocessing
import uvicorn                                                               # ASGI server for running FastAPI apps

# -----------------------------------------------------------------------------
# Configuration bootstrap
# -----------------------------------------------------------------------------

class Settings(BaseModel):
    """
    Application settings container.

    In a more complex system this class could be extended to load
    configuration from environment variables, configuration files,
    or a centralized configuration service. Here we keep it simple
    and focus on the model name only.
    """

    # Disable Pydantic reserved namespace restrictions for this model.
    model_config = ConfigDict(protected_namespaces=())

    # Hugging Face tokenizer model used for text preprocessing.
    tokenizer_name: str = "Goodmotion/spam-mail-classifier"

# Global settings instance used throughout the application.
settings = Settings()

# Load allowed origins from environment variables.
allowed_origin = os.getenv("FRONTEND_BASE_URL", "").strip()

# Normalize into a list for CORS configuration.
allowed_origins = [allowed_origin] if allowed_origin else []

# Path to the ONNX model file.
ONNX_MODEL_PATH = os.path.join(os.path.dirname(__file__), "model", "spam_classification_model.onnx")

# -----------------------------------------------------------------------------
# Schemas
# -----------------------------------------------------------------------------

class SpamRequest(BaseModel):
    """
    Request schema for the spam classification endpoint.

    Attributes
    ----------
    text : str
        The raw text message to be analyzed. This can be an SMS body,
        an email subject or body, or any other short free-form text.
    """

    # Text field received from the client for spam evaluation.
    text: str = Field(
        ...,
        description="Input message to classify (SMS, email text, etc.).",
        min_length=1,
    )

class SpamResponse(BaseModel):
    """
    Response schema for the spam classification endpoint.

    Attributes
    ----------
    label : str
        The predicted class label (e.g., 'SPAM', 'NOSPAM').
    score : float
        The confidence score associated with the predicted label.
        This is typically the softmax probability of the winning class.
    probabilities : Dict[str, float]
        The full probability distribution over all available labels.
        Keys are label names; values are probabilities in [0.0, 1.0].
    """

    # Disable Pydantic reserved namespace restrictions for this model.
    model_config = ConfigDict(protected_namespaces=())

    # Predicted class label returned by the classifier.
    label: str

    # Probability associated with the predicted label.
    score: float

    # Probability distribution across all model classes.
    probabilities: Dict[str, float]

# -----------------------------------------------------------------------------
# Classifier model
# -----------------------------------------------------------------------------

class SpamClassifier:
    """
    Wrapper for the text classifier served via ONNX Runtime.

    This class handles:
      * loading the HF tokenizer,
      * preparing inputs for inference,
      * executing the ONNX session,
      * converting logits into probabilities,
      * mapping predicted indices to labels.

    Parameters
    ----------
    tokenizer_name : str, optional
        Hugging Face tokenizer identifier. If omitted, the default from
        `settings.tokenizer_name` is used.

    Notes
    -----
    - The underlying model is executed through an ONNX Runtime session
      created from the `model/model.onnx` file on disk.
    - Inference is executed under `torch.inference_mode()` to reduce
      overhead when computing softmax probabilities.
    """

    def __init__(self, tokenizer_name: str | None = None) -> None:
        # Resolve tokenizer identifier
        self.tokenizer_name: str = tokenizer_name or settings.tokenizer_name

        # Load the tokenizer associated with the spam classification model.
        self.tokenizer = AutoTokenizer.from_pretrained(self.tokenizer_name)

        # Initialize the ONNX Runtime session for the exported classifier.
        self.session = rt.InferenceSession(ONNX_MODEL_PATH)

        # Cache input and output tensor names for efficient calls.
        self.input_names = [inp.name for inp in self.session.get_inputs()]
        self.output_names = [out.name for out in self.session.get_outputs()]

        # # Classification labels where index 0 represents NOSPAM and index 1 represents SPAM.
        self.labels = ["NOSPAM", "SPAM"]

    @torch.inference_mode()
    def predict(self, text: str) -> Tuple[str, float, Dict[str, float]]:
        """
        Run a forward pass through the ONNX model for a single input text.

        Parameters
        ----------
        text : str
            Raw input message to classify.

        Returns
        -------
        label : str
            Predicted label (e.g., 'SPAM', 'NOSPAM').
        score : float
            Probability associated with the predicted label.
        probabilities : Dict[str, float]
            Dictionary mapping each label to its probability.

        Workflow
        --------
        1. Tokenize the input text with padding, truncation, and a fixed maximum length.
        2. Prepare NumPy-based inputs compatible with ONNX Runtime.
        3. Pass the encoded inputs through the ONNX model session.
        4. Apply softmax to obtain class probabilities.
        5. Select the class index with the highest probability.
        6. Return the predicted label, its probability score, and the full distribution.
        """
        # Tokenize input text with padding and truncation to match model constraints.
        # We request NumPy tensors directly as ONNX Runtime consumes NumPy arrays.
        encoded = self.tokenizer(
            text,
            return_tensors="np",
            truncation=True,
            padding=True,
            max_length=128,
        )

        # Prepare input dictionary for ONNX Runtime using the cached input names.
        ort_inputs = {
            self.input_names[0]: encoded["input_ids"],
            self.input_names[1]: encoded["attention_mask"],
        }

        # Some exported models may include token_type_ids as an additional input.
        if "token_type_ids" in encoded and len(self.input_names) > 2:
            ort_inputs[self.input_names[2]] = encoded["token_type_ids"]

        # Execute a forward pass through the ONNX model to obtain logits.
        onnx_outputs = self.session.run(self.output_names, ort_inputs)
        logits_np = onnx_outputs[0]

        # Convert logits into a PyTorch tensor to reuse softmax and argmax utilities.
        logits = torch.from_numpy(logits_np)

        # Convert logits into a probability distribution.
        probabilities_tensor = torch.softmax(logits, dim=1)[0]

        # Identify the most probable class index.
        predicted_index: int = int(torch.argmax(probabilities_tensor).item())
        predicted_label: str = self.labels[predicted_index]

        # Extract the probability score for the predicted label.
        predicted_score: float = float(probabilities_tensor[predicted_index].item())

        # Construct a dictionary mapping labels to their probabilities.
        probability_dict: Dict[str, float] = {
            self.labels[i]: float(probabilities_tensor[i].item())
            for i in range(len(self.labels))
        }

        return predicted_label, predicted_score, probability_dict

# Global classifier instance reused across all API requests for optimal performance.
spam_classifier = SpamClassifier()

# -----------------------------------------------------------------------------
# Web API initialization and routes
# -----------------------------------------------------------------------------

# Create the FastAPI application instance with basic metadata.
app = FastAPI(
    title="Spam Classification Service",
    description=(
        "API for classifying messages as SPAM or NOSPAM."
    ),
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,              # Restrict cross-origin access to the specified origins
    allow_credentials=False,                    # Disable credentials to preserve a stateless API surface
    allow_methods=["GET", "POST"],              # Restrict to the required HTTP methods
    allow_headers=["Content-Type"],             # Allow only essential request headers
)

@app.get("/health")
def health_check() -> Dict[str, str]:
    """
    Health check endpoint.

    Returns
    -------
    Dict[str, str]
        A simple JSON object confirming that service is alive.

    Notes
    -----
    This endpoint is intentionally lightweight and does not perform
    any real inference. It is suitable for use by load balancers,
    orchestrators (e.g., Kubernetes), or uptime monitoring tools.
    """
    # Return a minimal status payload for liveness and basic diagnostics.
    return {"status": "ok"}

@app.post("/predict", response_model=SpamResponse)
def predict_spam(payload: SpamRequest) -> SpamResponse:
    """
    Classify the given text as SPAM or NON-SPAM.

    Parameters
    ----------
    payload : SpamRequest
        Incoming request payload containing the text to classify.

    Returns
    -------
    SpamResponse
        Structured response containing the predicted label, confidence
        score, full probability distribution, and the model name used.

    Examples
    --------
    Example request body (JSON):

    .. code-block:: json

        {
          "text": "Congratulations! You have won a free prize. Click here to claim."
        }

    Example response body (JSON):

    .. code-block:: json

        {
          "label": "SPAM",
          "score": 0.9873,
          "probabilities": {
            "SPAM": 0.9873,
            "NOSPAM": 0.0127
          }
        }
    """
    # Delegate prediction to the shared classifier instance backed by the ONNX model.
    predicted_label, predicted_score, probability_dict = spam_classifier.predict(
        payload.text
    )

    # Build and return a response object aligned with the public API schema.
    return SpamResponse(
        label=predicted_label,
        score=predicted_score,
        probabilities=probability_dict,
    )

# -----------------------------------------------------------------------------
# Application entrypoint
# -----------------------------------------------------------------------------

if __name__ == "__main__":
    """
    Entrypoint for launching the application runtime.

    Examples
    --------
    python app.py
        Starts the Web API interface backed by Uvicorn, exposing the
        spam classification service on the configured port.
    """
    # Resolve the listening port from environment variables with a safe default.
    port = int(os.getenv("PORT", os.getenv("BACKEND_PORT", "8000")))

    # Start the ASGI server and bind the FastAPI application instance.
    uvicorn.run("app:app", host="0.0.0.0", port=port)
