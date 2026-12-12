
from database import engine
from sqlalchemy import text

def register_donor(name, age, blood_group, phone, consent):

    with engine.begin() as connection:

        connection.execute(
            text("""
                INSERT INTO donors
                (name, age, blood_group, phone, consent)
                VALUES
                (:name, :age, :blood_group, :phone, :consent)
            """),
            {
                "name": name,
                "age": age,
                "blood_group": blood_group,
                "phone": phone,
                "consent": consent
            }
        )


def get_donors():

    with engine.connect() as connection:

        result = connection.execute(
            text("SELECT * FROM donors")
        )

        return result.fetchall()
