
from sqlalchemy import create_engine, text

# Connect to SQLite database
engine = create_engine("sqlite:///blood_bank.db")

def create_tables():

    with engine.begin() as connection:

        connection.execute(text("""
        CREATE TABLE IF NOT EXISTS donors (
            donor_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            blood_group TEXT NOT NULL,
            phone TEXT,
            consent BOOLEAN NOT NULL DEFAULT 0
        )
        """))

        connection.execute(text("""
        CREATE TABLE IF NOT EXISTS donations (
            donation_id INTEGER PRIMARY KEY AUTOINCREMENT,
            donor_id INTEGER NOT NULL,
            donation_date DATE NOT NULL,
            FOREIGN KEY (donor_id)
                REFERENCES donors(donor_id)
        )
        """))

        connection.execute(text("""
        CREATE TABLE IF NOT EXISTS blood_units (
            unit_id INTEGER PRIMARY KEY AUTOINCREMENT,
            donation_id INTEGER NOT NULL,
            component TEXT NOT NULL,
            blood_group TEXT NOT NULL,
            collection_date DATE NOT NULL,
            expiry_date DATE NOT NULL,
            status TEXT DEFAULT 'Available',
            FOREIGN KEY (donation_id)
                REFERENCES donations(donation_id)
        )
        """))

        connection.execute(text("""
        CREATE TABLE IF NOT EXISTS hospitals (
            hospital_id INTEGER PRIMARY KEY AUTOINCREMENT,
            hospital_name TEXT NOT NULL,
            contact TEXT
        )
        """))

        connection.execute(text("""
        CREATE TABLE IF NOT EXISTS requests (
            request_id INTEGER PRIMARY KEY AUTOINCREMENT,
            hospital_id INTEGER NOT NULL,
            blood_group TEXT NOT NULL,
            component TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            request_date DATE NOT NULL,
            status TEXT DEFAULT 'Pending',
            FOREIGN KEY (hospital_id)
                REFERENCES hospitals(hospital_id)
        )
        """))

        connection.execute(text("""
        CREATE TABLE IF NOT EXISTS reservations (
            reservation_id INTEGER PRIMARY KEY AUTOINCREMENT,
            request_id INTEGER NOT NULL,
            unit_id INTEGER NOT NULL,
            status TEXT DEFAULT 'Reserved',
            FOREIGN KEY (request_id)
                REFERENCES requests(request_id),
            FOREIGN KEY (unit_id)
                REFERENCES blood_units(unit_id)
        )
        """))

        connection.execute(text("""
        CREATE TABLE IF NOT EXISTS issues (
            issue_id INTEGER PRIMARY KEY AUTOINCREMENT,
            reservation_id INTEGER NOT NULL,
            issue_date DATE NOT NULL,
            issued_by INTEGER,
            FOREIGN KEY (reservation_id)
                REFERENCES reservations(reservation_id)
        )
        """))

        connection.execute(text("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL
        )
        """))

        connection.execute(text("""
        CREATE TABLE IF NOT EXISTS audit_logs (
            log_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            action TEXT NOT NULL,
            action_time DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id)
                REFERENCES users(user_id)
        )
        """))

    print("All database tables created successfully!")


if __name__ == "__main__":
    create_tables()
