from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
from contextlib import asynccontextmanager
from apscheduler.schedulers.background import BackgroundScheduler
from . import models, schemas, database, ticket_service, employee_service, analytics_service, escalation_service

# Create tables
models.Base.metadata.create_all(bind=database.engine)

# Scheduler for escalation
scheduler = BackgroundScheduler()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    scheduler.add_job(
        lambda: escalation_service.EscalationService.check_and_escalate(next(database.get_db())),
        'interval',
        minutes=5
    )
    scheduler.start()
    yield
    # Shutdown
    scheduler.shutdown()

app = FastAPI(title="AI Ticketing System", lifespan=lifespan)

# Employee endpoints
@app.post("/employees/", response_model=schemas.EmployeeResponse)
def create_employee(employee: schemas.EmployeeCreate, db: Session = Depends(database.get_db)):
    return employee_service.EmployeeService.create_employee(employee, db)

@app.get("/employees/", response_model=List[schemas.EmployeeResponse])
def get_employees(skip: int = 0, limit: int = 100, db: Session = Depends(database.get_db)):
    return employee_service.EmployeeService.get_employees(db, skip=skip, limit=limit)

@app.get("/employees/{employee_id}", response_model=schemas.EmployeeResponse)
def get_employee(employee_id: int, db: Session = Depends(database.get_db)):
    employee = employee_service.EmployeeService.get_employee(db, employee_id)
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee

@app.put("/employees/{employee_id}", response_model=schemas.EmployeeResponse)
def update_employee(employee_id: int, employee: schemas.EmployeeCreate, db: Session = Depends(database.get_db)):
    return employee_service.EmployeeService.update_employee(employee_id, employee, db)

@app.delete("/employees/{employee_id}")
def deactivate_employee(employee_id: int, db: Session = Depends(database.get_db)):
    return employee_service.EmployeeService.deactivate_employee(employee_id, db)

# Ticket endpoints
@app.post("/tickets/", response_model=schemas.TicketResponse)
def create_ticket(ticket: schemas.TicketCreate, db: Session = Depends(database.get_db)):
    return ticket_service.TicketService.create_ticket(ticket, db)

@app.get("/tickets/", response_model=List[schemas.TicketResponse])
def get_tickets(skip: int = 0, limit: int = 100, db: Session = Depends(database.get_db)):
    tickets = db.query(models.Ticket).offset(skip).limit(limit).all()
    return tickets

@app.get("/tickets/{ticket_id}", response_model=schemas.TicketResponse)
def get_ticket(ticket_id: int, db: Session = Depends(database.get_db)):
    ticket = db.query(models.Ticket).filter(models.Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket

@app.put("/tickets/{ticket_id}", response_model=schemas.TicketResponse)
def update_ticket(ticket_id: int, update_data: schemas.TicketUpdate, db: Session = Depends(database.get_db)):
    ticket = ticket_service.TicketService.update_ticket_status(ticket_id, update_data, db)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket

@app.post("/tickets/{ticket_id}/notes")
def add_internal_note(ticket_id: int, note: schemas.InternalNoteCreate, db: Session = Depends(database.get_db)):
    return ticket_service.TicketService.add_internal_note(ticket_id, note, db)

@app.post("/tickets/{ticket_id}/feedback")
def add_feedback(ticket_id: int, feedback: schemas.AutoResolutionFeedback, db: Session = Depends(database.get_db)):
    success = ticket_service.TicketService.add_auto_resolution_feedback(ticket_id, feedback.helpful, db)
    if not success:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return {"message": "Feedback recorded"}

# Analytics endpoint
@app.get("/analytics/", response_model=schemas.AnalyticsResponse)
def get_analytics(db: Session = Depends(database.get_db)):
    return analytics_service.AnalyticsService.get_analytics(db)

@app.get("/tickets/{ticket_id}/timeline")
def get_timeline(ticket_id: int, db: Session = Depends(database.get_db)):
    timeline = db.query(models.TicketTimeline).filter(models.TicketTimeline.ticket_id == ticket_id).order_by(models.TicketTimeline.created_at.desc()).all()
    return timeline

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)