# Cold-Chain Pharmaceutical Distribution & Recall Lineage System

A normalized 3NF MySQL Relational Database connected to a Python Flask dashboard for automated temperature excursion detection and real-time batch recall traceability.

## Tech Stack
- **Backend:** Python, Flask, `mysql-connector-python`
- **Database:** MySQL (XAMPP / phpMyAdmin)
- **Frontend:** HTML, CSS, Jinja2

## Features
- 6 normalized (3NF) tables: `FACILITY`, `PRODUCT_BATCH`, `SHIPMENT`, `SHIPMENT_BATCH`, `SENSOR_READING`, `EXCURSION_EVENT`
- Automated `AFTER INSERT` MySQL trigger (`trg_detect_temperature_excursion`) to detect breaches and flag shipments
- Analytical SQL view (`v_shipment_temperature_analytics`) using window functions (`LAG`, rolling averages)
- Live Flask dashboard to log sensor readings and trace affected batches

## How to Run Locally
1. Start **Apache** and **MySQL** in XAMPP.
2. Import `cold_chain_db.sql` into phpMyAdmin under a database named `cold_chain_db`.
3. Install dependencies:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
