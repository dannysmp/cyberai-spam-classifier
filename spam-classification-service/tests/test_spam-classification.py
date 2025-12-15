"""
Unit tests for Spam Classification Service
=======================================================

Purpose
-------
Validate that the HTTP API exposed by the Spam Classification Service
respects a stable contract for health checks and prediction responses.
These tests are intended as fast regression checks when evolving the
service implementation, configuration, or model wrapper.

Scope
-----
- Structural validation of the /health and /predict endpoints.
- Basic type and range checks for returned fields.
- No direct assertions about semantic model accuracy.

Notes
-----
- Tests rely on the FastAPI TestClient and run entirely in-process.
- The underlying transformer model is treated as a black box. The
  tests only verify response shape and invariants, not classification
  quality.
"""

# -----------------------------------------------------------------------------
# Libraries
# -----------------------------------------------------------------------------

# Standard libraries
import json                                # JSON serialization and parsing for response validation

# Third-party libraries
from fastapi.testclient import TestClient  # HTTP client for validating FastAPI endpoint behavior during tests

# Local modules
from app import app                        # Application instance

# -----------------------------------------------------------------------------
# Configuration bootstrap
# -----------------------------------------------------------------------------

# Initialize the FastAPI test client
client = TestClient(app)

# -----------------------------------------------------------------------------
# Unit test: Validation of the health endpoint
# -----------------------------------------------------------------------------

def test_health_endpoint_returns_ok_status() -> None:
    """
    Validate that the /health endpoint returns a minimal, well-formed payload.

    Expectations
    -----------
    - HTTP 200 response.
    - JSON object containing the key "status".
    - status is the literal string "ok".
    """

    # Issue a GET request to the health endpoint.
    response = client.get("/health")
    assert response.status_code == 200

    # Parse the JSON payload returned by the service.
    payload = response.json()
    assert isinstance(payload, dict)

    # Validate mandatory response field.
    assert "status" in payload

    # Validate field expected value.
    assert payload["status"] == "ok"

# -----------------------------------------------------------------------------
# Unit test: Validation of the response schema
# -----------------------------------------------------------------------------

def test_predict_endpoint_accepts_valid_payload_and_returns_expected_keys() -> None:
    """
    Validate that /predict accepts a well-formed request and returns
    the expected response schema.

    Expectations
    -----------
    - HTTP 200 response.
    - JSON object with keys: "label", "score", "probabilities".
    - label is a string.
    - score is a float.
    - probabilities is a dictionary mapping labels to float scores.
    """

    # Construct a representative valid request payload.
    request_body = {"text": "Congratulations! You won a free gift."}

    # Submit the request to the prediction endpoint.
    response = client.post("/predict", json=request_body)
    assert response.status_code == 200

    # Parse and validate the returned JSON structure.
    payload = response.json()
    assert isinstance(payload, dict)

    # Expected top-level keys defined by the public API schema.
    for key in ("label", "score", "probabilities"):
        assert key in payload

    # Validate field types and basic invariants.
    assert isinstance(payload["label"], str)
    assert isinstance(payload["score"], (float, int))
    assert isinstance(payload["probabilities"], dict)

def test_predict_probabilities_are_normalized_and_consistent_with_score() -> None:
    """
    Validate that probability values are well-formed and consistent
    with the reported score.

    Expectations
    -----------
    - Each probability is within [0.0, 1.0].
    - The sum of probabilities is approximately 1.0.
    - The reported score matches the probability of the predicted label
      within a small tolerance.
    """

    # Construct a minimal valid request.
    request_body = {"text": "This is a neutral sample message."}

    # Issue the request to the prediction endpoint.
    response = client.post("/predict", json=request_body)
    assert response.status_code == 200

    # Extract structured prediction fields.
    payload = response.json()
    probabilities = payload["probabilities"]
    label = payload["label"]
    score = float(payload["score"])

    # Validate numerical constraints on probability values.
    prob_values = list(probabilities.values())
    assert all(isinstance(v, (float, int)) for v in prob_values)
    assert all(0.0 <= float(v) <= 1.0 for v in prob_values)

    # Probabilities should approximately sum to 1.0.
    total_prob = sum(float(v) for v in prob_values)
    assert 0.99 <= total_prob <= 1.01

    # Score should match the probability of the predicted label.
    assert label in probabilities
    predicted_prob = float(probabilities[label])
    assert abs(predicted_prob - score) <= 1e-6

# -----------------------------------------------------------------------------
# Unit test: Validation of error handling
# -----------------------------------------------------------------------------

def test_predict_endpoint_rejects_missing_text_field() -> None:
    """
    Validate that /predict enforces the request schema and rejects
    payloads that do not contain the required `text` field.

    Expectations
    -----------
    - HTTP 422 Unprocessable Entity for an invalid payload.
    """

    # Construct a payload missing the required 'text' field.
    invalid_payload = {}

    # Submit the payload and expect a schema validation error.
    response = client.post("/predict", json=invalid_payload)
    assert response.status_code == 422

def test_predict_endpoint_rejects_empty_text() -> None:
    """
    Validate that /predict rejects an empty text value in the request.

    Expectations
    -----------
    - HTTP 422 Unprocessable Entity when `text` is an empty string,
      as enforced by the Pydantic schema (min_length=1).
    """

    # Construct a payload with an empty message string.
    request_body = {"text": ""}

    # Submit the payload and verify that validation rules are enforced.
    response = client.post("/predict", json=request_body)
    assert response.status_code == 422

# -----------------------------------------------------------------------------
# Smoke test: JSON serialization compatibility
# -----------------------------------------------------------------------------

def test_predict_response_is_json_serializable() -> None:
    """
    Validate that the response payload from /predict can be serialized
    back to JSON without errors.

    This provides a basic guarantee that the schema only contains
    JSON-compatible types.
    """

    # Construct a valid request for the serialization smoke test.
    request_body = {"text": "Quick smoke test for JSON serialization."}

    # Issue the request to the prediction endpoint.
    response = client.post("/predict", json=request_body)
    assert response.status_code == 200

    # Extract the parsed JSON payload returned by the service.
    payload = response.json()

    # Attempt to serialize the payload back to a JSON string to verify compatibility.
    serialized = json.dumps(payload)
    assert isinstance(serialized, str)
    assert len(serialized) > 0
