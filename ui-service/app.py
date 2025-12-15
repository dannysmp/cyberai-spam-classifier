"""
UI Service
==========================================

Overview
--------
Streamlit-based web user interface for the Spam Classification Service.
This application allows users to submit short text messages (e.g., SMS,
email fragments, or chat messages) and visualize the model prediction,
confidence score, and full probability distribution returned by the
backend API.

Scope
-----
1) Provide a simple, responsive interface to:
   - Enter a message to classify as SPAM or NOSPAM.
   - Display the predicted label and confidence.
   - Visualize class probabilities in a compact chart.
2) Expose basic diagnostic information:
   - Backend health status.
3) Maintain a lightweight local interaction history for the user session.

Design Principles
-----------------
- UI and backend responsibilities are clearly separated.
- Backend base URL is externalized via environment variable:
  BACKEND_BASE_URL for UI calls into the backend API.
- Network calls are wrapped with minimal error handling and timeouts.
- Streamlit layout emphasizes clarity and quick feedback.

Usage
-----
Run locally with Streamlit:

    streamlit run app.py

Environment variables:

    BACKEND_BASE_URL
        Base URL of the Spam Classification Service.
        Example: "http://localhost:8000"
"""

# -----------------------------------------------------------------------------
# Libraries
# -----------------------------------------------------------------------------

# Standard libraries
import os                                          # Environment variable access for runtime configuration
from typing import Dict, Any, Optional             # Type hints for API responses and internal helpers

# Third-party libraries
import streamlit as st                             # Streamlit framework for building the web UI
import httpx                                       # HTTP client used to communicate with the backend API
import altair as alt                               # Declarative statistical visualization library
import pandas as pd                                # DataFrame manipulation for chart generation

# -----------------------------------------------------------------------------
# Configuration bootstrap
# -----------------------------------------------------------------------------

# Resolve the backend base URL from environment variables.
# This value is used for all HTTP calls to the Spam Classification Service.
BACKEND_BASE_URL: str = os.getenv("BACKEND_BASE_URL", "http://localhost:8000").rstrip("/")

# Default timeout (in seconds) for outbound HTTP requests to the backend.
HTTP_TIMEOUT_SECONDS: float = 10.0

# -----------------------------------------------------------------------------
# Backend client helpers
# -----------------------------------------------------------------------------

def get_health_status() -> Optional[Dict[str, Any]]:
    """
    Query the backend /health endpoint to retrieve basic service status.

    Returns
    -------
    Optional[Dict[str, Any]]
        Parsed JSON payload when the call succeeds, or None if the
        backend is unreachable or returns a non-2xx status code.
    """
    # Full endpoint URL for the health check.
    url = f"{BACKEND_BASE_URL}/health"

    try:
        # Use a short-lived HTTP client with a bounded timeout to prevent UI blocking.
        with httpx.Client(timeout=HTTP_TIMEOUT_SECONDS) as client:
            response = client.get(url)

        # Raise an exception on non-success HTTP responses.
        response.raise_for_status()

        # Return the parsed JSON payload.
        return response.json()

    except Exception:
        # Suppress low-level network details. The UI treats None as “unavailable”.
        return None

def classify_message(text: str) -> Optional[Dict[str, Any]]:
    """
    Call the /predict endpoint of the backend with the given message.

    Parameters
    ----------
    text : str
        Free-form message to classify as SPAM or NOSPAM.

    Returns
    -------
    Optional[Dict[str, Any]]
        Parsed JSON payload when the call succeeds, or None if the
        backend is unreachable or returns a non-2xx status code.
    """
    # Full endpoint URL for model inference.
    url = f"{BACKEND_BASE_URL}/predict"

    # Payload expected by the backend.
    payload = {"text": text}

    try:
        # Perform the POST request using a controlled timeout.
        with httpx.Client(timeout=HTTP_TIMEOUT_SECONDS) as client:
            response = client.post(url, json=payload)

        # Raise an exception for invalid HTTP statuses.
        response.raise_for_status()

        # Return parsed prediction results.
        return response.json()

    except Exception:
        # Return None so the UI can display a safe fallback message.
        return None

# -----------------------------------------------------------------------------
# UI helpers
# -----------------------------------------------------------------------------

def render_header() -> None:
    """
    Render the main page header and subtitle.
    """
    # Main application title and subtitle.
    st.title("📨 Spam Detection")
    st.caption("Interactive interface for spam message classification.")

def render_backend_status() -> None:
    """
    Render a compact diagnostics panel with the backend health status.
    """
    with st.sidebar:
        # Sidebar section for settings and diagnostics.
        st.subheader("Spam Detection • Settings")

        # Show the configured backend base URL as read-only metadata.
        st.text_input(
            "Backend base URL",
            BACKEND_BASE_URL,
            help="Endpoint used by this UI to contact the spam classification backend.",
            disabled=True,
        )

        # Action buttons for health checks and session history reset.
        btn_col_left, btn_col_right = st.columns(2)
        health_clicked = btn_col_left.button("Health check", use_container_width=True)
        reset_history_clicked = btn_col_right.button(
            "Reset history", use_container_width=True
        )

        # Container used to display health check output.
        status_container = st.container()

        if health_clicked:
            status_payload = get_health_status()

            if not status_payload:
                with status_container:
                    st.error("Backend is unreachable or returned an invalid response.")
                    st.write(f"Configured BACKEND_BASE_URL: `{BACKEND_BASE_URL}`")
            else:
                status = status_payload.get("status", "unknown")

                with status_container:
                    if status == "ok":
                        st.success("Backend is healthy.")
                    else:
                        st.warning(f"Backend reported status: {status}")

        # Clear the local session history when requested.
        if reset_history_clicked:
            st.session_state.pop("history", None)
            st.session_state.pop("last_message", None)
            st.session_state.pop("last_prediction", None)
            st.session_state["clear_message_input"] = True
            st.rerun()

def render_classification_form() -> None:
    """
    Render the main message input area and classification controls.
    """
    st.subheader("Message classification")

    # Initialize session state used for managing the input field.
    if "message_input" not in st.session_state:
        st.session_state["message_input"] = ""
    if "clear_message_input" not in st.session_state:
        st.session_state["clear_message_input"] = False

    # Apply pending input reset before rendering the widget.
    if st.session_state["clear_message_input"]:
        st.session_state["message_input"] = ""
        st.session_state["clear_message_input"] = False

    # Main text area used as the primary input for the user message.
    message = st.text_area(
        "Enter the message to analyze",
        placeholder="Example: Congratulations! You have won a free prize...",
        height=140,
        key="message_input",
    )

    # Center the action buttons within a four-column layout.
    spacer_left, col_left, col_right, spacer_right = st.columns([1, 1, 1, 1])
    classify_clicked = col_left.button(
        "Classify message",
        type="primary",
        use_container_width=True,
    )
    clear_clicked = col_right.button("Clear input", use_container_width=True)

    # Mark the input field for clearing and trigger a rerun when requested.
    if clear_clicked:
        st.session_state["clear_message_input"] = True
        st.rerun()

    # Only attempt classification when the user explicitly submits a message.
    if classify_clicked:
        if not message.strip():
            st.warning("Please enter a non-empty message before classifying.")
            return

        # Show a spinner while the backend classification is in progress.
        with st.spinner("Contacting the Spam Classification Service..."):
            prediction = classify_message(message)

        # Surface a generic error if the backend call fails.
        if prediction is None:
            st.error("Failed to retrieve a prediction from the backend.")
            return

        # First update the session history.
        update_session_history(message, prediction)

        # Persist the last prediction in session state for rendering after rerun.
        st.session_state["last_message"] = message
        st.session_state["last_prediction"] = prediction

        # Mark the input field to be cleared on the next render cycle and rerun.
        st.session_state["clear_message_input"] = True
        st.rerun()

    # Render the most recent prediction after rerun so results persist even when the input box is cleared.
    if "last_message" in st.session_state and "last_prediction" in st.session_state:
        render_classification_result(
            st.session_state["last_message"],
            st.session_state["last_prediction"],
        )

def render_classification_result(message: str, prediction: Dict[str, Any]) -> None:
    """
    Render the model prediction, confidence score, and probability breakdown.

    Parameters
    ----------
    message : str
        Original message submitted by the user.
    prediction : Dict[str, Any]
        Parsed JSON payload returned by the backend /predict endpoint.
    """
    # Add vertical spacing and center the section title.
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(
        "<h3 style='text-align:center;'>Prediction result</h3>",
        unsafe_allow_html=True,
    )
    st.markdown("<br>", unsafe_allow_html=True)

    # Extract key prediction fields with sensible fallbacks.
    label = prediction.get("label", "UNKNOWN")
    score = float(prediction.get("score", 0.0))
    probabilities = prediction.get("probabilities", {})

    # Layout definition. Summary on the left, probability chart on the right.
    col_summary, col_chart = st.columns([3, 2])

    # Summary section.
    with col_summary:
        # Predicted label.
        if label.upper() == "SPAM":
            st.markdown("**Predicted label:** 🚨 `SPAM`")
        elif label.upper() in ("NOSPAM", "HAM", "NON-SPAM", "NONSPAM"):
            st.markdown("**Predicted label:** ✅ `NOSPAM`")
        else:
            st.markdown(f"**Predicted label:** `{label}`")

        # Confidence score.
        st.markdown(f"**Confidence score:** `{score:.4f}`")

        # Original message for context.
        st.markdown("**Analyzed message:**")
        st.write(message)

    # Probability chart.
    with col_chart:
        if isinstance(probabilities, dict) and probabilities:
            # Centered title for the probability chart.
            st.markdown(
                "<h6 style='text-align:center; margin-bottom: 0.5rem;'>Class probabilities</h6>",
                unsafe_allow_html=True,
            )

            # Prepare data with raw labels and display labels.
            prob_items = sorted(probabilities.items(), key=lambda kv: kv[0])
            rows = []
            for raw_label, prob in prob_items:
                raw_upper = str(raw_label).upper()
                if raw_upper == "SPAM":
                    display_label = "Spam"
                elif raw_upper in ("NOSPAM", "HAM", "NON-SPAM", "NONSPAM"):
                    display_label = "No spam"
                else:
                    display_label = str(raw_label).title()

                rows.append(
                    {
                        "raw_label": raw_upper,
                        "Label": display_label,
                        "Probability": float(prob),
                    }
                )

            df = pd.DataFrame(rows)

            # Color mapping. SPAM (red), NOSPAM (green). Others use a default color.
            color_scale = alt.Scale(
                domain=["SPAM", "NOSPAM"],
                range=["#FF4B4B", "#30C46A"],
            )

            chart = (
                alt.Chart(df)
                .mark_bar()
                .encode(
                    x=alt.X("Label:N", title="Label"),
                    y=alt.Y("Probability:Q", title="Probability"),
                    color=alt.Color("raw_label:N", scale=color_scale, legend=None),
                    tooltip=["Label", "Probability"],
                )
                .properties(height=260)
            )

            st.altair_chart(chart, use_container_width=True)

    # Allow inspection of the raw backend payload for debugging or demos.
    with st.expander("Raw prediction payload"):
        st.json(prediction)

    # Recent classifications displayed as a collapsible section.
    render_history_panel()

def update_session_history(message: str, prediction: Dict[str, Any]) -> None:
    """
    Store the latest interaction in the Streamlit session state.

    Parameters
    ----------
    message : str
        Original message submitted by the user.
    prediction : Dict[str, Any]
        Parsed backend prediction payload.
    """
    # Initialize the history container on first use.
    if "history" not in st.session_state:
        st.session_state["history"] = []

    # Append a compact entry with key details from the interaction.
    st.session_state["history"].append(
        {
            "message": message,
            "label": prediction.get("label"),
            "score": prediction.get("score"),
        }
    )

def render_history_panel() -> None:
    """
    Render a panel with recent classification history for the session.
    """
    # Retrieve the in-memory history for the current user session.
    history = st.session_state.get("history", [])

    with st.expander("Recent classifications", expanded=False):
        if not history:
            st.write("No classifications have been performed in this session yet.")
            return

        # Show up to the last ten interactions, most recent first.
        for entry in reversed(history[-10:]):
            label = str(entry.get("label", "UNKNOWN"))
            score = float(entry.get("score", 0.0))
            message = entry.get("message", "")

            # Group each record visually for easier scanning.
            st.markdown(f"**Predicted label:** `{label}`")
            st.markdown(f"**Confidence score:** `{score:.4f}`")
            st.markdown("**Message:**")
            st.write(message)
            st.markdown("---")

# -----------------------------------------------------------------------------
# Streamlit application
# -----------------------------------------------------------------------------

def main() -> None:
    """
    Entrypoint for the Streamlit UI application.
    """
    # Configure page layout and visual settings.
    st.set_page_config(
        page_title="Spam Detection",
        page_icon="📨",
        layout="wide",
    )

    # Render header and backend diagnostics.
    render_header()
    render_backend_status()

    # Render message input flow and prediction results.
    render_classification_form()

# -----------------------------------------------------------------------------
# Application entrypoint
# -----------------------------------------------------------------------------

if __name__ == "__main__":
    # Launch the Streamlit UI when executed as a standalone module.
    main()
