from sqlalchemy import Column, Integer, String, Text, DateTime
import datetime
from .database import Base

class DashboardData(Base):
    __tablename__ = "dashboard_data"
    
    id = Column(Integer, primary_key=True, index=True)
    module_name = Column(String, unique=True, index=True)  # e.g., "produccion", "ppr", "calidad"
    json_payload = Column(Text) # El resultado del scraping en JSON
    last_updated = Column(DateTime, default=datetime.datetime.utcnow)
