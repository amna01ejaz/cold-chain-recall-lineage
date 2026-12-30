from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)
app.secret_key = "cold_chain_secret_key"

DB_CONFIG = {
    "host": "127.0.0.1",
    "user": "root",
    "password": "",  # Default XAMPP MySQL password is empty
    "database": "cold_chain_db",
}


def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)


@app.route("/")
def index():
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # 1. Batch Recall Lineage Query (same query verified in phpMyAdmin)
        cursor.execute("""
            SELECT
                pb.batch_id,
                pb.product_name,
                ee.excursion_id,
                ee.started_at AS breach_time,
                ee.peak_temp_c,
                s.shipment_id,
                f_orig.facility_name AS origin_facility,
                f_dest.facility_name AS destination_facility,
                s.status AS shipment_status
            FROM EXCURSION_EVENT ee
            JOIN SHIPMENT s ON ee.shipment_id = s.shipment_id
            JOIN SHIPMENT_BATCH sb ON s.shipment_id = sb.shipment_id
            JOIN PRODUCT_BATCH pb ON sb.batch_id = pb.batch_id
            JOIN FACILITY f_orig ON s.origin_facility_id = f_orig.facility_id
            JOIN FACILITY f_dest ON s.dest_facility_id = f_dest.facility_id
            ORDER BY ee.started_at DESC
        """)
        recalls = cursor.fetchall()

        # 2. All Shipments
        cursor.execute("""
            SELECT
                s.shipment_id,
                f_orig.facility_name AS origin_facility,
                f_dest.facility_name AS destination_facility,
                s.status
            FROM SHIPMENT s
            JOIN FACILITY f_orig ON s.origin_facility_id = f_orig.facility_id
            JOIN FACILITY f_dest ON s.dest_facility_id = f_dest.facility_id
            ORDER BY s.shipment_id ASC
        """)
        shipments = cursor.fetchall()

        # 3. Quick Summary Counts
        cursor.execute("SELECT COUNT(*) AS count FROM PRODUCT_BATCH")
        total_batches = cursor.fetchone()["count"]

        cursor.execute("SELECT COUNT(*) AS count FROM EXCURSION_EVENT")
        total_excursions = cursor.fetchone()["count"]

        cursor.execute("SELECT COUNT(*) AS count FROM FACILITY")
        total_facilities = cursor.fetchone()["count"]

        return render_template(
            "index.html",
            recalls=recalls,
            shipments=shipments,
            total_batches=total_batches,
            total_excursions=total_excursions,
            total_facilities=total_facilities,
        )
    except Error as e:
        return f"<h3>Database Connection Error:</h3><p>{e}</p>", 500
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


@app.route("/add_reading", methods=["POST"])
def add_reading():
    shipment_id = request.form.get("shipment_id")
    temperature_c = request.form.get("temperature_c")

    if not shipment_id or not temperature_c:
        flash("Please provide both Shipment ID and Temperature.", "error")
        return redirect(url_for("index"))

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Inserts a sensor reading (your MySQL AFTER INSERT trigger runs automatically!)
        # Note: If your sensor_reading temperature column has a different name, update 'temp_c' below.
        cursor.execute(
            """
            INSERT INTO SENSOR_READING (shipment_id, temp_c, recorded_at)
            VALUES (%s, %s, NOW())
            """,
            (shipment_id, float(temperature_c)),
        )
        conn.commit()
        flash(
            f"Reading of {temperature_c}°C logged for Shipment #{shipment_id}. "
            "Trigger checked threshold automatically.",
            "success",
        )
    except Error as e:
        flash(f"Error logging reading: {e}", "error")
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)