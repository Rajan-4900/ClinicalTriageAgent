from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "sqlite:///./triage.db"

# Create SQLite Database Engine
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class TriageRecord(Base):
    __tablename__ = "triage_records"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, default="Unknown")
    age = Column(Integer)
    symptoms = Column(String)
    bp = Column(Integer)
    spo2 = Column(Integer)
    heart_rate = Column(Integer)
    pain = Column(Integer)
    priority = Column(Integer)
    department = Column(String)

# Initialize the table
Base.metadata.create_all(bind=engine)

def save_triage_record(patient_input: dict, predicted_output: dict):
    """
    Saves a single triage evaluation into the SQLite database.
    """
    db = SessionLocal()
    try:
        db_record = TriageRecord(
            name=patient_input.get("name", "Unknown"),
            age=patient_input["age"],
            symptoms=patient_input["symptoms"],
            bp=patient_input["bp"],
            spo2=patient_input["spo2"],
            heart_rate=patient_input["heart_rate"],
            pain=patient_input["pain"],
            priority=predicted_output["priority"],
            department=predicted_output["department"],
        )
        db.add(db_record)
        db.commit()
    finally:
        db.close()
