
from database import engine
from sqlalchemy import text


def add_blood_unit(donor_id, component, blood_group,
                   collection_date, expiry_date):

    with engine.begin() as connection:

        # Create donation record
        donation = connection.execute(text("""
            INSERT INTO donations (donor_id, donation_date)
            VALUES (:donor_id, :donation_date)
        """), {
            "donor_id": donor_id,
            "donation_date": collection_date
        })

        donation_id = donation.lastrowid

        # Create blood unit linked to that donation
        connection.execute(text("""
            INSERT INTO blood_units
            (donation_id, component, blood_group,
             collection_date, expiry_date, status)
            VALUES
            (:donation_id, :component, :blood_group,
             :collection_date, :expiry_date, 'Available')
        """), {
            "donation_id": donation_id,
            "component": component,
            "blood_group": blood_group,
            "collection_date": collection_date,
            "expiry_date": expiry_date
        })


def get_blood_units():

    with engine.connect() as connection:

        result = connection.execute(text("""
            SELECT
                blood_units.unit_id,
                donors.name,
                blood_units.component,
                blood_units.blood_group,
                blood_units.collection_date,
                blood_units.expiry_date,
                blood_units.status
            FROM blood_units
            JOIN donations
                ON blood_units.donation_id = donations.donation_id
            JOIN donors
                ON donations.donor_id = donors.donor_id
            ORDER BY blood_units.unit_id DESC
        """))

        return result.fetchall()


def get_available_units_count():

    with engine.connect() as connection:

        result = connection.execute(text("""
            SELECT COUNT(*)
            FROM blood_units
            WHERE status = 'Available'
            AND expiry_date >= date('now')
        """))

        return result.scalar()
