import json
from pathlib import Path

import streamlit as st

DISEASE_DATA_PATH = Path(__file__).parent / "dataset" / "diseases.json"


def load_disease_data():
    with DISEASE_DATA_PATH.open(encoding="utf-8") as file:
        return json.load(file)


@st.dialog("Disease details", width="large")
def info(disease):
    image_col, details_col = st.columns([0.9, 1.1])
    with image_col:
        st.image(disease["image"], width="stretch", alt=disease["title"])
    with details_col:
        st.subheader(disease["title"])
        scientific_name = disease.get("name2", "").strip()
        if scientific_name and scientific_name.lower() != disease["title"].lower():
            st.caption(scientific_name)
        st.write(disease["description"])
        if disease.get("link"):
            st.link_button("Read reference", disease["link"], width="content")

    prevention = disease.get("prevention", [])
    solutions = disease.get("solution", [])
    if prevention:
        st.subheader("Prevention")
        for item in prevention:
            st.markdown(f"- {item}")
    if solutions:
        st.subheader("Solutions")
        for item in solutions:
            st.markdown(f"- {item}")


def main():
    st.title("Coffee leaf diseases")
    st.caption(
        "Learn to recognize common coffee leaf conditions and review practical management guidance."
    )

    diseases = load_disease_data()
    columns_per_row = 2
    for start in range(0, len(diseases), columns_per_row):
        columns = st.columns(columns_per_row, gap="large")
        for column, (index, disease) in zip(
            columns, enumerate(diseases[start : start + columns_per_row], start)
        ):
            with column:
                with st.container(border=True):
                    st.image(
                        disease["thumbnail"],
                        width="stretch",
                        alt=f"{disease['title']} leaf symptom",
                    )
                    st.subheader(disease["title"])
                    scientific_name = disease.get("name2", "").strip()
                    if scientific_name and scientific_name.lower() != disease["title"].lower():
                        st.caption(scientific_name)
                    if st.button(
                        "View Details",
                        key=f"disease_details_{index}",
                        type="secondary",
                        width="stretch",
                    ):
                        info(disease)
