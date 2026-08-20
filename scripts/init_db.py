import os
from sqlalchemy import create_engine, Column, Integer, String, Float, Date
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import date
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5433/enterprise_db")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class FinancialMetric(Base):
    __tablename__ = "financial_metrics"

    id = Column(Integer, primary_key=True, index=True)
    metric_name = Column(String, index=True)
    value = Column(Float)
    recorded_date = Column(Date)
    department = Column(String)

def init_db():
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    
    # Check if data already exists
    if db.query(FinancialMetric).first():
        print("Data already exists. Skipping initialization.")
        db.close()
        return

    print("Inserting mock financial data...")
    mock_data = [
        FinancialMetric(metric_name="Q1 Revenue", value=1500000.0, recorded_date=date(2023, 3, 31), department="Sales"),
        FinancialMetric(metric_name="Q2 Revenue", value=1800000.0, recorded_date=date(2023, 6, 30), department="Sales"),
        FinancialMetric(metric_name="Q3 Revenue", value=2100000.0, recorded_date=date(2023, 9, 30), department="Sales"),
        FinancialMetric(metric_name="Q4 Revenue", value=2500000.0, recorded_date=date(2023, 12, 31), department="Sales"),
        FinancialMetric(metric_name="Marketing Spend Q3", value=450000.0, recorded_date=date(2023, 9, 30), department="Marketing"),
        FinancialMetric(metric_name="R&D Spend Q3", value=600000.0, recorded_date=date(2023, 9, 30), department="Engineering"),
    ]

    db.add_all(mock_data)
    db.commit()
    db.close()
    print("Database initialization complete.")

if __name__ == "__main__":
    init_db()
