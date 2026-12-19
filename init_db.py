from app.database.database import Base, engine

# Import tables so SQLAlchemy knows they exist
from app.database.tables import (
    Alert,
    EventLog,
    OperatorActionLog
)


def initialize_database():
    """
    Creates all database tables if they do not already exist.
    """

    Base.metadata.create_all(bind=engine)

    print("Database initialized successfully!")