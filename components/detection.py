import streamlit as st
from components.ui_manager import manage_ui_state
from modules.detection_utils import initialize_session_state
from modules.cache_management import limit_cache_size


def main(theme_colors=None):
    initialize_session_state()
    limit_cache_size(max_entries=50)

    current_model_config = {
        "disease_model_mode": "Ensemble",
        "detection_model_choice": "Disease",
        "confidence": 0.6,
        "overlap_threshold": 0.3,
    }
    st.session_state["current_model_config"] = current_model_config
    st.session_state["drive"] = None
    st.session_state["PARENT_FOLDER_ID"] = None
    st.session_state["batch_mode"] = False
    manage_ui_state(theme_colors)


if __name__ == "__main__":
    main()
