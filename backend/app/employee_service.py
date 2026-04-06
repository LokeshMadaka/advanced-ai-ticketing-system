from sqlalchemy.orm import Session
from . import models, schemas

class EmployeeService:
    @staticmethod
    def create_employee(employee_data: schemas.EmployeeCreate, db: Session):
        db_employee = models.Employee(**employee_data.dict())
        db.add(db_employee)
        db.commit()
        db.refresh(db_employee)
        return db_employee
    
    @staticmethod
    def get_employees(db: Session, skip: int = 0, limit: int = 100):
        return db.query(models.Employee).filter(models.Employee.is_active == True).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_employee(db: Session, employee_id: int):
        return db.query(models.Employee).filter(models.Employee.id == employee_id).first()
    
    @staticmethod
    def update_employee(employee_id: int, employee_data: schemas.EmployeeCreate, db: Session):
        employee = db.query(models.Employee).filter(models.Employee.id == employee_id).first()
        if employee:
            for key, value in employee_data.dict().items():
                setattr(employee, key, value)
            db.commit()
            db.refresh(employee)
        return employee
    
    @staticmethod
    def deactivate_employee(employee_id: int, db: Session):
        employee = db.query(models.Employee).filter(models.Employee.id == employee_id).first()
        if employee:
            employee.is_active = False
            db.commit()
        return employee