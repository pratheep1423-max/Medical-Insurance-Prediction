import os
import mysql.connector


def get_mysql_config():
    return {
        "host": os.environ.get("MYSQL_HOST", "localhost"),
        "port": int(os.environ.get("MYSQL_PORT", 3306)),
        "user": os.environ.get("MYSQL_USER", "root"),
        "password": os.environ.get("MYSQL_PASSWORD", ""),
        "database": os.environ.get("MYSQL_DATABASE", "insura_ai"),
    }


def init_mysql_db():
    cfg = get_mysql_config()
    db_name = cfg.pop("database")
    try:
        conn = mysql.connector.connect(**cfg)
        cur = conn.cursor()
        cur.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}`")
        cur.execute(f"USE `{db_name}`")
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS predictions (
                id INT AUTO_INCREMENT PRIMARY KEY,
                timestamp VARCHAR(32) NOT NULL,
                age INT NOT NULL,
                gender VARCHAR(16) NOT NULL,
                bmi FLOAT NOT NULL,
                children INT NOT NULL,
                smoker VARCHAR(8) NOT NULL,
                region VARCHAR(32) NOT NULL,
                predicted_cost DOUBLE NOT NULL
            )
            """
        )
        conn.commit()
        cur.close()
        conn.close()
        return True
    except Exception:
        return False


def save_prediction_to_mysql(record):
    cfg = get_mysql_config()
    try:
        conn = mysql.connector.connect(**cfg)
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO predictions (timestamp, age, gender, bmi, children, smoker, region, predicted_cost)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                record["Timestamp"],
                int(record["Age"]),
                record["Gender"],
                float(record["BMI"]),
                int(record["Children"]),
                record["Smoker"],
                record["Region"],
                float(record["Predicted Cost ($)"]),
            ),
        )
        conn.commit()
        cur.close()
        conn.close()
        return True
    except Exception:
        return False


def load_predictions_from_mysql():
    cfg = get_mysql_config()
    try:
        conn = mysql.connector.connect(**cfg)
        cur = conn.cursor()
        cur.execute(
            "SELECT timestamp, age, gender, bmi, children, smoker, region, predicted_cost "
            "FROM predictions ORDER BY id ASC"
        )
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return [
            {
                "Timestamp": r[0],
                "Age": r[1],
                "Gender": r[2],
                "BMI": r[3],
                "Children": r[4],
                "Smoker": r[5],
                "Region": r[6],
                "Predicted Cost ($)": r[7],
            }
            for r in rows
        ]
    except Exception:
        return []
