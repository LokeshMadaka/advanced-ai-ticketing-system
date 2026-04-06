from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from . import models, schemas

class AnalyticsService:
    @staticmethod
    def get_analytics(db: Session) -> schemas.AnalyticsResponse:
        # Total counts
        total_tickets = db.query(models.Ticket).count()
        open_tickets = db.query(models.Ticket).filter(
            models.Ticket.status.in_([models.TicketStatus.NEW, models.TicketStatus.ASSIGNED, 
                                     models.TicketStatus.IN_PROGRESS, models.TicketStatus.PENDING_INFO])
        ).count()
        resolved_tickets = db.query(models.Ticket).filter(
            models.Ticket.status == models.TicketStatus.RESOLVED
        ).count()
        auto_resolved_tickets = db.query(models.Ticket).filter(
            models.Ticket.auto_resolved == True
        ).count()
        
        # Escalated tickets (tickets with escalation timeline events in last 7 days)
        escalated_tickets = db.query(models.TicketTimeline).filter(
            models.TicketTimeline.action == "Escalated",
            models.TicketTimeline.created_at >= datetime.utcnow() - timedelta(days=7)
        ).count()
        
        # Department breakdown
        departments = ["Engineering", "HR", "Finance", "IT", "Marketing", "Legal", "Product", "General"]
        department_breakdown = []
        for dept in departments:
            open = db.query(models.Ticket).filter(
                models.Ticket.suggested_department == dept,
                models.Ticket.status.in_([models.TicketStatus.NEW, models.TicketStatus.ASSIGNED, 
                                         models.TicketStatus.IN_PROGRESS])
            ).count()
            resolved = db.query(models.Ticket).filter(
                models.Ticket.suggested_department == dept,
                models.Ticket.status == models.TicketStatus.RESOLVED
            ).count()
            if open > 0 or resolved > 0:
                department_breakdown.append(schemas.DepartmentLoad(department=dept, open_tickets=open, resolved_tickets=resolved))
        
        # Average resolution time by department
        avg_resolution_by_dept = {}
        for dept in departments:
            avg = db.query(func.avg(models.Ticket.estimated_resolution_time)).filter(
                models.Ticket.suggested_department == dept,
                models.Ticket.status == models.TicketStatus.RESOLVED
            ).scalar()
            if avg:
                avg_resolution_by_dept[dept] = round(avg, 2)
        
        # Top 5 categories this week
        week_ago = datetime.utcnow() - timedelta(days=7)
        top_categories = db.query(
            models.Ticket.category, 
            func.count(models.Ticket.id).label('count')
        ).filter(
            models.Ticket.created_at >= week_ago
        ).group_by(
            models.Ticket.category
        ).order_by(
            func.count(models.Ticket.id).desc()
        ).limit(5).all()
        
        top_categories_list = [{"category": cat.value, "count": count} for cat, count in top_categories]
        
        # Auto-resolution success rate
        helpful_feedback = db.query(models.Ticket).filter(
            models.Ticket.auto_resolved == True,
            models.Ticket.auto_resolution_feedback == True
        ).count()
        total_feedback = db.query(models.Ticket).filter(
            models.Ticket.auto_resolved == True,
            models.Ticket.auto_resolution_feedback.isnot(None)
        ).count()
        
        success_rate = (helpful_feedback / total_feedback * 100) if total_feedback > 0 else 0.0
        
        return schemas.AnalyticsResponse(
            total_tickets=total_tickets,
            open_tickets=open_tickets,
            resolved_tickets=resolved_tickets,
            auto_resolved_tickets=auto_resolved_tickets,
            escalated_tickets=escalated_tickets,
            department_breakdown=department_breakdown,
            avg_resolution_time_by_dept=avg_resolution_by_dept,
            top_categories=top_categories_list,
            auto_resolution_success_rate=round(success_rate, 2)
        )