import gspread
import streamlit as st
from oauth2client.service_account import ServiceAccountCredentials
from modules.image_uploader import get_service_account_credentials
from pathlib import Path
from contextlib import closing
import sqlite3

# Define the scope for Google Sheets API
SCOPES = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive",
]

# Path to your service account credentials JSON file (Upload it to your project)
CREDENTIALS_FILE = "coffeediseasedb-1ef5f42ae808.json"

# Google Sheet name
SHEET_NAME = "CoffeeDiseaseData"
LOCAL_DATABASE = Path(__file__).resolve().parents[1] / "data" / "detections.sqlite3"


def _get_local_connection():
    """Open the local detections database, creating its table if needed."""
    LOCAL_DATABASE.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(LOCAL_DATABASE)
    connection.row_factory = sqlite3.Row
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS detections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            disease_detected TEXT NOT NULL,
            confidence REAL,
            latitude REAL,
            longitude REAL,
            altitude REAL
        )
        """
    )
    return connection


def authenticate_google_sheets():
    """Authenticate with Google Sheets API using service account credentials from Streamlit Secrets."""
    credentials_dict = get_service_account_credentials()
    if credentials_dict is None:
        return None

    creds = ServiceAccountCredentials.from_json_keyfile_dict(credentials_dict, SCOPES)
    client = gspread.authorize(creds)
    return client


def get_or_create_worksheet():
    """Retrieve the Google Sheet or create it if it doesn't exist."""
    client = authenticate_google_sheets()
    if client is None:
        return None

    try:
        sheet = client.open(SHEET_NAME)
    except gspread.SpreadsheetNotFound:
        sheet = client.create(SHEET_NAME)
        sheet.share(client.auth.service_account_email, perm_type="user", role="writer")

    # Get first worksheet
    worksheet = sheet.sheet1

    # Set up headers if they don't exist
    if worksheet.row_count == 0:
        worksheet.append_row(
            [
                "Timestamp",
                "Disease Detected",
                "Confidence",
                "Latitude",
                "Longitude",
                "Altitude",
            ]
        )

    return worksheet


def save_detection_to_database(disease_name, confidence, gps_data, date_taken):
    """Save disease detection results and GPS data to Google Sheets, but don't add timestamp if missing."""
    worksheet = get_or_create_worksheet()
    if worksheet is None:
        with closing(_get_local_connection()) as connection, connection:
            connection.execute(
                """
                INSERT INTO detections (
                    timestamp, disease_detected, confidence, latitude, longitude, altitude
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    date_taken.isoformat() if date_taken else None,
                    disease_name,
                    confidence,
                    (gps_data or {}).get("latitude"),
                    (gps_data or {}).get("longitude"),
                    (gps_data or {}).get("altitude"),
                ),
            )
        return "Data saved locally."

    # Format date taken if available, otherwise leave it blank
    formatted_date = date_taken.strftime("%Y-%m-%d") if date_taken else "N/A"

    # Create an entry
    entry = [
        formatted_date,  # Either actual image taken time or blank
        disease_name,
        confidence,
        (gps_data or {}).get("latitude", "N/A"),
        (gps_data or {}).get("longitude", "N/A"),
        (gps_data or {}).get("altitude", "N/A"),
    ]
    print(f"Writing to sheet: {worksheet.title}")
    # Append data to Google Sheets
    worksheet.append_row(entry)

    return "Data saved successfully!"


# 🔹 Fetch all locations from Google Sheets for disease tracking
def fetch_all_locations():
    """Fetch all disease detection data from Google Sheets."""
    client = authenticate_google_sheets()
    if client is None:
        with closing(_get_local_connection()) as connection:
            rows = connection.execute(
                """
                SELECT
                    timestamp AS Timestamp,
                    disease_detected AS "Disease Detected",
                    confidence AS Confidence,
                    latitude AS Latitude,
                    longitude AS Longitude,
                    altitude AS Altitude
                FROM detections
                ORDER BY id
                """
            ).fetchall()
        return [dict(row) for row in rows]

    sheet = client.open(SHEET_NAME).sheet1  # First worksheet
    records = sheet.get_all_records()
    return records if records else []
