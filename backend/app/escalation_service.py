from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from . import models

class EscalationService:
    @staticmethod
    def check_and_escalate(db: Session):
        # Find critical/high tickets that haven't been updated in 2 hours
        two_hours_ago = datetime.utcnow() - timedelta(hours=2)
        
        escalated_tickets = db.query(models.Ticket).filter(
            models.Ticket.severity.in_([models.Severity.CRITICAL, models.Severity.HIGH]),
            models.Ticket.status == models.TicketStatus.ASSIGNED,
            models.Ticket.updated_at <= two_hours_ago,
            models.Ticket.resolution_path == "Assign to department"
        ).all()
        
        for ticket in escalated_tickets:
            # Find another available employee in same department
            available_employee = db.query(models.Employee).filter(
                models.Employee.department == ticket.suggested_department,
                models.Employee.availability_status == "Available",
                models.Employee.is_active == True,
                models.Employee.id != ticket.assignee_id
            ).first()
            
            if available_employee:
                # Reassign
                old_assignee = ticket.assignee_id
                ticket.assignee_id = available_employee.id
                ticket.updated_at = datetime.utcnow()
                
                # Update loads
                if old_assignee:
                    old_emp = db.query(models.Employee).filter(models.Employee.id == old_assignee).first()
                    if old_emp:
                        old_emp.current_ticket_load -= 1
                available_employee.current_ticket_load += 1
                
                # Add timeline event
                timeline = models.TicketTimeline(
                    ticket_id=ticket.id,
                    action="Escalated",
                    description=f"Ticket auto-escalated and reassigned to {available_employee.name} due to no response in 2 hours",
                    created_by="Auto-Escalation System"
                )
                db.add(timeline)
                db.commit()
        
        return len(escalated_tickets)