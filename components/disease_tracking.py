from datetime import date

import pandas as pd
import plotly.express as px
import streamlit as st

from components.config.settings import DISEASE_COLORS, DISEASE_NAMES, canonical_disease_name
from modules.database import fetch_all_locations, save_detection_to_database

MAP_CENTER = {"lat": 13.32, "lon": 75.77}
MAP_ZOOM = 8


def main(theme_colors=None):
    st.title("Disease map")

    with st.expander("Add a disease report to the map", expanded=True):
        st.caption("Enter the observation's GPS coordinates in decimal degrees.")
        with st.form("add_disease_map_report"):
            disease_name = st.selectbox(
                "Disease",
                DISEASE_NAMES,
                index=None,
                placeholder="Choose a disease",
                required=True,
            )
            confidence = st.number_input(
                "Confidence (%)",
                min_value=0.0,
                max_value=100.0,
                value=100.0,
                step=1.0,
            )
            report_date = st.date_input("Report date", value=date.today())
            latitude_col, longitude_col = st.columns(2)
            with latitude_col:
                latitude = st.number_input(
                    "Latitude",
                    min_value=-90.0,
                    max_value=90.0,
                    value=None,
                    placeholder="e.g. 13.3161",
                    format="%.6f",
                    required=True,
                )
            with longitude_col:
                longitude = st.number_input(
                    "Longitude",
                    min_value=-180.0,
                    max_value=180.0,
                    value=None,
                    placeholder="e.g. 75.7738",
                    format="%.6f",
                    required=True,
                )
            submitted = st.form_submit_button("Add report", type="primary")

        if submitted:
            if latitude is None or longitude is None:
                st.error("Enter both GPS coordinates.")
            elif latitude == 0.0 and longitude == 0.0:
                st.error("Coordinates cannot both be 0.0.")
            else:
                try:
                    result = save_detection_to_database(
                        disease_name,
                        confidence,
                        {"latitude": latitude, "longitude": longitude},
                        report_date,
                    )
                    st.success(f"Report added. {result}")
                except Exception as error:
                    st.error(f"Could not save the map report: {error}")

    locations = fetch_all_locations()
    if not locations:
        st.info(
            "The map is empty until a report with GPS coordinates is saved. Add one above, or save a GPS-tagged disease detection from Home."
        )
        return

    df = pd.DataFrame(locations)
    df.columns = [str(column).strip().lower() for column in df.columns]
    required_columns = {"disease detected", "confidence", "latitude", "longitude"}
    if not required_columns.issubset(df.columns):
        st.error("Saved disease reports are missing required map fields.")
        return

    df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
    df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")
    df["disease detected"] = df["disease detected"].map(canonical_disease_name)
    df = df.dropna(subset=["latitude", "longitude", "disease detected"])
    if df.empty:
        st.info(
            "Saved reports need a known disease and usable GPS coordinates to appear on the map."
        )
        return

    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    else:
        df["timestamp"] = pd.NaT
    df["year"] = df["timestamp"].dt.year

    st.caption("Disease markers may overlap; zoom in for a clearer view.")
    map_col, filter_col = st.columns([0.72, 0.28], gap="large")
    with filter_col:
        with st.container(border=True):
            st.subheader("Filters")
            disease_filter = st.selectbox(
                "Disease",
                ["All", *DISEASE_NAMES],
                key="map_disease_filter",
            )
            years = sorted(df["year"].dropna().astype(int).unique().tolist())
            selected_year = st.selectbox(
                "Year", ["All", *[str(year) for year in years]], key="map_year_filter"
            )

        with st.container(border=True):
            st.subheader("Disease legend")
            for name in DISEASE_NAMES:
                st.markdown(
                    f"<div style='display:flex;align-items:center;gap:10px;margin:8px 0;'>"
                    f"<span style='width:10px;height:10px;border-radius:50%;background:{DISEASE_COLORS[name]};'></span>"
                    f"<span>{name}</span></div>",
                    unsafe_allow_html=True,
                )

    filtered_df = df.copy()
    if disease_filter != "All":
        filtered_df = filtered_df[filtered_df["disease detected"] == disease_filter]
    if selected_year != "All":
        filtered_df = filtered_df[filtered_df["year"] == int(selected_year)]

    with map_col:
        if filtered_df.empty:
            st.info("No reports match the selected filters.")
        else:
            grouped = (
                filtered_df.groupby(
                    ["disease detected", "latitude", "longitude"], dropna=False
                )
                .agg(confidence=("confidence", "max"), reports=("confidence", "size"))
                .reset_index()
            )
            fig = px.scatter_map(
                grouped,
                lat="latitude",
                lon="longitude",
                color="disease detected",
                color_discrete_map=DISEASE_COLORS,
                hover_name="disease detected",
                hover_data={
                    "confidence": ":.1f",
                    "reports": True,
                    "latitude": ":.5f",
                    "longitude": ":.5f",
                },
                center=MAP_CENTER,
                zoom=MAP_ZOOM,
                size_max=15,
                opacity=0.85,
                map_style="open-street-map",
            )
            fig.update_layout(
                margin={"r": 0, "t": 0, "l": 0, "b": 0},
                height=560,
                legend_title_text="Disease",
            )
            st.plotly_chart(
                fig,
                width="stretch",
                alt="Coffee disease reports around Chikkamagaluru, Kodagu, and Hassan",
            )

        timeline_data = filtered_df.dropna(subset=["timestamp"])
        if not timeline_data.empty:
            monthly = (
                timeline_data.groupby(
                    [timeline_data["timestamp"].dt.to_period("M"), "disease detected"]
                )
                .size()
                .reset_index(name="reports")
            )
            monthly["month"] = monthly["timestamp"].astype(str)
            trend = px.line(
                monthly,
                x="month",
                y="reports",
                color="disease detected",
                color_discrete_map=DISEASE_COLORS,
                markers=True,
                title="Disease reports over time",
            )
            st.plotly_chart(
                trend,
                width="stretch",
                alt="Monthly coffee disease reports by disease type",
            )


if __name__ == "__main__":
    main()
