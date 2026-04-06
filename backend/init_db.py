from app.database import engine, Base
from app.models import Employee
from sqlalchemy.orm import Session

Base.metadata.create_all(bind=engine)

db = Session(engine)
sample_employees = [
    Employee(name="John Doe", email="john@company.com", department="Engineering", 
             role="Senior Engineer", skill_tags="Database,Python,DevOps", 
             current_ticket_load=2, availability_status="Available"),
    Employee(name="Jane Smith", email="jane@company.com", department="HR", 
             role="HR Manager", skill_tags="Payroll,Recruitment,Onboarding", 
             current_ticket_load=1, availability_status="Available"),
    Employee(name="Bob Wilson", email="bob@company.com", department="IT", 
             role="IT Support", skill_tags="Networking,Access,Hardware", 
             current_ticket_load=3, availability_status="Busy"),
]
for emp in sample_employees:
    if not db.query(Employee).filter(Employee.email == emp.email).first():
        db.add(emp)
db.commit()
db.close()
print("Database initialized with sample employees.")