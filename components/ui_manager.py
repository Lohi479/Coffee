import hashlib
import json
import random
import time
from collections import Counter, defaultdict
from pathlib import Path

import streamlit as st
from PIL import Image

from modules.cache_management import clear_cache, limit_cache_size, update_cache_entry
from modules.detection_utils import get_cache_key, initialize_session_state, run_detection
from modules.gps_utils import get_gps_location, save_location_data

DISEASE_DATA_PATH = Path(__file__).parent / "dataset" / "diseases.json"


def load_disease_data():
    try:
        with DISEASE_DATA_PATH.open(encoding="utf-8") as file:
            return json.load(file)
    except (OSError, json.JSONDecodeError):
        return []


def get_random_solution(disease_name, disease_data):
    """Return a stored recommendation matching a detected disease label."""
    normalized = disease_name.lower().replace("-", " ")
    for disease in disease_data:
        names = (disease.get("title", ""), disease.get("name2", ""))
        if any(normalized in name.lower().replace("-", " ") for name in names):
            solutions = disease.get("solution", [])
            return random.choice(solutions) if solutions else None
    return None


def render_instructions(*_args, **_kwargs):
    st.title("Coffee leaf disease detection")
    st.caption("Upload a clear coffee leaf image to identify visible disease symptoms.")
    upload_epoch = st.session_state.get("upload_epoch", 0)
    uploaded_image = st.file_uploader(
        "Upload a leaf image",
        type=["jpg", "jpeg", "png", "bmp", "webp"],
        accept_multiple_files=False,
        key=f"instructions_uploader_{upload_epoch}",
    )
    return uploaded_image, uploaded_image is not None


def _confidence_color(confidence):
    if confidence >= 80:
        return "#2E7D32", "High confidence"
    if confidence >= 60:
        return "#B7791F", "Moderate confidence"
    return "#B91C1C", "Low confidence"


def render_results(source_img, current_model_config):
    if source_img is None:
        st.info("Upload a leaf image to begin.")
        return

    image_hash = hashlib.md5(source_img.getvalue()).hexdigest()
    if image_hash != st.session_state.get("current_image_hash", ""):
        st.session_state["current_image_hash"] = image_hash
        clear_cache()
        st.session_state["saved_to_database"] = False
        st.session_state["saved_to_drive"] = False
        st.session_state["detection_run"] = False
        st.session_state["last_result_image"] = None
        st.session_state["last_model_config"] = {}

    cache_key = get_cache_key(source_img, current_model_config)
    cached = st.session_state.image_detection_cache.get(cache_key)

    if cached is not None:
        results = cached
    else:
        started = time.perf_counter()
        try:
            with st.spinner("Analyzing image…"):
                results = run_detection(source_img, current_model_config)
            if results and results.get("result_image") is not None:
                results["processing_time"] = time.perf_counter() - started
                update_cache_entry(cache_key, results)
        except Exception as error:
            st.error(f"Detection failed: {error}")
            return

    if not results or results.get("result_image") is None:
        st.error("Detection could not process this image. Try another image.")
        return

    st.session_state["detected_diseases"] = results.get("detected_diseases", [])
    st.session_state["all_disease_detections"] = results.get("all_disease_detections", [])
    st.session_state["disease_confidences"] = results.get("disease_confidences", {})
    st.session_state["all_disease_instances"] = results.get("all_disease_instances", [])
    st.session_state["last_result_image"] = results["result_image"]
    st.session_state["processing_time"] = results.get("processing_time", 0)
    st.session_state["detection_run"] = True
    st.session_state["last_model_config"] = current_model_config.copy()

    original_col, detected_col = st.columns(2, gap="large")
    with original_col:
        with st.container(border=True):
            source_img.seek(0)
            st.image(Image.open(source_img), caption="Original image", width="stretch")
    with detected_col:
        with st.container(border=True):
            st.image(results["result_image"], caption="Detected image", width="stretch")

    detected_diseases = st.session_state["detected_diseases"]
    confidences = st.session_state["disease_confidences"]
    if detected_diseases:
        top_disease = max(detected_diseases, key=lambda name: confidences.get(name, 0))
        confidence = float(confidences.get(top_disease, 0))
        confidence_color, confidence_label = _confidence_color(confidence)
        class_col, confidence_col = st.columns(2, gap="large")
        class_col.metric("Detected class", top_disease.title(), border=True)
        with confidence_col:
            st.metric("Confidence", f"{confidence:.1f}%", border=True)
            st.markdown(
                f"<span style='display:inline-block;background:{confidence_color}18;color:{confidence_color};"
                f"padding:4px 10px;border-radius:999px;font-weight:600'>{confidence_label}</span>",
                unsafe_allow_html=True,
            )
    else:
        st.info("No disease was detected in this image.")

    all_instances = st.session_state["all_disease_instances"]
    tabs = st.tabs(["Summary", "Detailed Analysis"] if all_instances else ["Summary"])
    with tabs[0]:
        if detected_diseases:
            st.subheader("Detection summary")
            counts = Counter(st.session_state["all_disease_detections"])
            for disease_name in detected_diseases:
                st.markdown(
                    f"- **{disease_name.title()}** — {confidences.get(disease_name, 0):.1f}% confidence"
                    + (f" · {counts[disease_name]} detections" if counts[disease_name] > 1 else "")
                )

            database_disabled = st.session_state.get("saved_to_database", False) or all(
                disease.lower() in {"healthy", "arabica", "liberica", "robusta"}
                for disease in detected_diseases
            )
            if st.button(
                "Save to Database",
                type="primary",
                width="stretch",
                disabled=database_disabled,
            ):
                try:
                    gps_data = get_gps_location(source_img)
                    saveable = [
                        disease for disease in detected_diseases
                        if disease.lower() not in {"healthy", "arabica", "liberica", "robusta"}
                        and confidences.get(disease, 0) >= 60
                    ]
                    if not saveable:
                        st.warning("No disease detection met the save confidence threshold.")
                    else:
                        for disease in saveable:
                            save_location_data(source_img, disease, confidences[disease], gps_data)
                        st.session_state["saved_to_database"] = True
                        st.success("Disease detection saved.")
                except Exception as error:
                    st.error(f"Could not save detection: {error}")
            elif database_disabled and st.session_state.get("saved_to_database", False):
                st.caption("This detection has already been saved.")
        else:
            st.info("No disease detection summary is available for this image.")

    if all_instances:
        with tabs[1]:
            st.subheader("Detection details")
            disease_data = load_disease_data()
            grouped = defaultdict(list)
            for name, score in all_instances:
                grouped[name].append(float(score))
            for name, scores in grouped.items():
                with st.expander(f"{name.title()} · {len(scores)} detection(s)"):
                    for index, score in enumerate(scores, start=1):
                        st.markdown(f"- Detection {index}: **{score:.1f}%** confidence")
                    recommendation = get_random_solution(name, disease_data)
                    if recommendation:
                        st.caption(f"Recommendation: {recommendation}")

    _, action_col, _ = st.columns([1, 2, 1])
    with action_col:
        if st.button("Try another image", type="secondary", width="stretch"):
            st.session_state["uploaded_files"] = None
            st.session_state["current_image_hash"] = ""
            st.session_state["detection_run"] = False
            st.session_state["saved_to_database"] = False
            st.session_state["upload_epoch"] = st.session_state.get("upload_epoch", 0) + 1
            st.rerun()


def manage_ui_state(theme_colors=None):
    initialize_session_state()
    limit_cache_size(max_entries=50)
    current_model_config = st.session_state.get("current_model_config", {})
    uploaded_image = st.session_state.get("uploaded_files")

    if uploaded_image is None:
        uploaded_image, has_file = render_instructions()
        if has_file:
            st.session_state["uploaded_files"] = uploaded_image
            st.rerun()
    else:
        render_results(uploaded_image, current_model_config)
