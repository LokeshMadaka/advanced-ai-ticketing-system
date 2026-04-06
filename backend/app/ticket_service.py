from sqlalchemy.orm import Session
from datetime import datetime
from . import models, schemas, ai_service

class TicketService:
    @staticmethod
    def create_ticket(ticket_data: schemas.TicketCreate, db: Session):
        # Step 1: AI Analysis
        ai_result = ai_service.AITicketAnalyzer.analyze_ticket(
            ticket_data.title, 
            ticket_data.description, 
            db
        )
        
        # Step 2: Create ticket with AI analysis
        db_ticket = models.Ticket(
            title=ticket_data.title,
            description=ticket_data.description,
            user_email=ticket_data.user_email,
            category=ai_result.category,
            ai_summary=ai_result.ai_summary,
            severity=ai_result.severity,
            resolution_path=ai_result.recommended_resolution_path,
            sentiment=ai_result.sentiment,
            suggested_department=ai_result.suggested_department,
            suggested_employee_id=ai_result.suggested_employee_id,
            confidence_score=ai_result.confidence_score,
            estimated_resolution_time=ai_result.estimated_resolution_time,
            status=models.TicketStatus.NEW
        )
        
        db.add(db_ticket)
        db.commit()
        db.refresh(db_ticket)
        
        # Step 3: Auto-resolve or Assign
        if ai_result.recommended_resolution_path == "Auto-resolve":
            auto_response = ai_service.AITicketAnalyzer.generate_auto_response(
                ticket_data.title, 
                ticket_data.description, 
                ai_result.ai_summary
            )
            db_ticket.auto_resolved = True
            db_ticket.auto_response = auto_response
            db_ticket.status = models.TicketStatus.RESOLVED
            db_ticket.resolved_at = datetime.utcnow()
            db.commit()
            
            # Add timeline event
            timeline = models.TicketTimeline(
                ticket_id=db_ticket.id,
                action="Auto-resolved",
                description=f"Ticket auto-resolved by AI. Response: {auto_response[:100]}...",
                created_by="AI System"
            )
            db.add(timeline)
            db.commit()
        else:
            # Assign to suggested employee if valid
            if ai_result.suggested_employee_id:
                employee = db.query(models.Employee).filter(
                    models.Employee.id == ai_result.suggested_employee_id,
                    models.Employee.is_active == True
                ).first()
                if employee and employee.availability_status == "Available":
                    db_ticket.assignee_id = employee.id
                    employee.current_ticket_load += 1
                    db_ticket.status = models.TicketStatus.ASSIGNED
                    
                    timeline = models.TicketTimeline(
                        ticket_id=db_ticket.id,
                        action="Assigned",
                        description=f"Ticket assigned to {employee.name} ({employee.department})",
                        created_by="AI System"
                    )
                    db.add(timeline)
                    db.commit()
        
        return db_ticket
    
    @staticmethod
    def update_ticket_status(ticket_id: int, status_update: schemas.TicketUpdate, db: Session):
        ticket = db.query(models.Ticket).filter(models.Ticket.id == ticket_id).first()
        if not ticket:
            return None
        
        old_status = ticket.status
        if status_update.status:
            ticket.status = status_update.status
            if status_update.status == models.TicketStatus.RESOLVED:
                ticket.resolved_at = datetime.utcnow()
            
            timeline = models.TicketTimeline(
                ticket_id=ticket.id,
                action="Status Changed",
                description=f"Status changed from {old_status} to {status_update.status}",
                created_by="System"
            )
            db.add(timeline)
        
        if status_update.assignee_id:
            old_assignee = ticket.assignee_id
            ticket.assignee_id = status_update.assignee_id
            if old_assignee:
                old_emp = db.query(models.Employee).filter(models.Employee.id == old_assignee).first()
                if old_emp:
                    old_emp.current_ticket_load -= 1
            new_emp = db.query(models.Employee).filter(models.Employee.id == status_update.assignee_id).first()
            if new_emp:
                new_emp.current_ticket_load += 1
            
            timeline = models.TicketTimeline(
                ticket_id=ticket.id,
                action="Reassigned",
                description=f"Ticket reassigned to employee ID {status_update.assignee_id}",
                created_by="System"
            )
            db.add(timeline)
        
        db.commit()
        db.refresh(ticket)
        return ticket
    
    @staticmethod
    def add_internal_note(ticket_id: int, note_data: schemas.InternalNoteCreate, db: Session):
        note = models.InternalNote(
            ticket_id=ticket_id,
            note=note_data.note,
            created_by=note_data.created_by
        )
        db.add(note)
        
        timeline = models.TicketTimeline(
            ticket_id=ticket_id,
            action="Internal Note Added",
            description=f"Note added by {note_data.created_by}",
            created_by=note_data.created_by
        )
        db.add(timeline)
        db.commit()
        return note
    
    @staticmethod
    def add_auto_resolution_feedback(ticket_id: int, helpful: bool, db: Session):
        ticket = db.query(models.Ticket).filter(models.Ticket.id == ticket_id).first()
        if ticket:
            ticket.auto_resolution_feedback = helpful
            db.commit()
            return True
        return False