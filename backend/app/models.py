from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Float, Boolean, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from .database import Base

class TicketStatus(str, enum.Enum):
    NEW = "new"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    PENDING_INFO = "pending_info"
    RESOLVED = "resolved"
    CLOSED = "closed"

class Severity(str, enum.Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class Category(str, enum.Enum):
    BILLING = "billing"
    BUG = "bug"
    ACCESS = "access"
    HR = "hr"
    SERVER = "server"
    DB = "db"
    FEATURE = "feature"
    OTHER = "other"

class Sentiment(str, enum.Enum):
    FRUSTRATED = "frustrated"
    NEUTRAL = "neutral"
    POLITE = "polite"

class Employee(Base):
    __tablename__ = "employees"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    department = Column(String, nullable=False)
    role = Column(String, nullable=False)
    skill_tags = Column(String)  # Comma-separated
    avg_resolution_time = Column(Float, default=0.0)  # in hours
    current_ticket_load = Column(Integer, default=0)
    availability_status = Column(String, default="Available")  # Available, Busy, On Leave
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    assigned_tickets = relationship("Ticket", back_populates="assignee")

class Ticket(Base):
    __tablename__ = "tickets"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    user_email = Column(String, nullable=False)
    
    # AI Analysis Fields
    category = Column(Enum(Category), nullable=False)
    ai_summary = Column(Text, nullable=False)
    severity = Column(Enum(Severity), nullable=False)
    resolution_path = Column(String, nullable=False)  # Auto-resolve or Assign
    sentiment = Column(Enum(Sentiment), nullable=False)
    suggested_department = Column(String, nullable=True)
    suggested_employee_id = Column(Integer, nullable=True)
    confidence_score = Column(Float, nullable=False)
    estimated_resolution_time = Column(Integer, nullable=False)  # in hours
    
    # Ticket Management
    status = Column(Enum(TicketStatus), default=TicketStatus.NEW)
    assignee_id = Column(Integer, ForeignKey("employees.id"), nullable=True)
    auto_resolved = Column(Boolean, default=False)
    auto_response = Column(Text, nullable=True)
    auto_resolution_feedback = Column(Boolean, nullable=True)  # True=Helpful, False=Not Helpful
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)
    
    # Relationships
    assignee = relationship("Employee", back_populates="assigned_tickets")
    timeline_events = relationship("TicketTimeline", back_populates="ticket", cascade="all, delete-orphan")
    internal_notes = relationship("InternalNote", back_populates="ticket", cascade="all, delete-orphan")

class TicketTimeline(Base):
    __tablename__ = "ticket_timelines"
    
    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(Integer, ForeignKey("tickets.id"), nullable=False)
    action = Column(String, nullable=False)  # Created, Assigned, Status Changed, etc.
    description = Column(Text, nullable=False)
    created_by = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    ticket = relationship("Ticket", back_populates="timeline_events")

class InternalNote(Base):
    __tablename__ = "internal_notes"
    
    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(Integer, ForeignKey("tickets.id"), nullable=False)
    note = Column(Text, nullable=False)
    created_by = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    ticket = relationship("Ticket", back_populates="internal_notes")