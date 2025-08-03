from flask import Blueprint, render_template, request, jsonify, redirect, url_for, session, flash
from flask_babel import gettext as _
from datetime import datetime, timedelta
import json
from models import Patient, Service, Appointment, Visit, Invoice, Payment
from app import db
from auth import login_required
from calendar_integration import create_calendar_event, delete_calendar_event

main = Blueprint('main', __name__)

@main.route('/')
def index():
    return redirect(url_for('main.booking'))

@main.route('/booking')
def booking():
    services = Service.query.all()
    return render_template('booking.html', services=services)

@main.route('/dashboard')
@login_required
def dashboard():
    today = datetime.now().date()
    today_appointments = Appointment.query.filter(
        db.func.date(Appointment.start) == today
    ).join(Patient).join(Service).all()
    
    # Statistics
    total_patients = Patient.query.count()
    total_appointments = Appointment.query.count()
    pending_invoices = Invoice.query.filter_by(status='UNPAID').count()
    
    return render_template('dashboard.html', 
                         appointments=today_appointments,
                         total_patients=total_patients,
                         total_appointments=total_appointments,
                         pending_invoices=pending_invoices)

@main.route('/patient/<int:patient_id>')
@login_required
def patient_profile(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    visits = Visit.query.filter_by(patient_id=patient_id).order_by(Visit.visit_date.desc()).all()
    invoices = Invoice.query.filter_by(patient_id=patient_id).order_by(Invoice.issued_at.desc()).all()
    services = Service.query.all()
    
    return render_template('patient.html', 
                         patient=patient, 
                         visits=visits, 
                         invoices=invoices,
                         services=services)

@main.route('/finance')
@login_required
def finance():
    outstanding_invoices = Invoice.query.filter(
        Invoice.status.in_(['UNPAID', 'PARTIAL'])
    ).join(Patient).all()
    
    # Calculate monthly revenue (PostgreSQL compatible)
    monthly_revenue = db.session.query(
        db.func.to_char(Payment.paid_at, 'YYYY-MM').label('month'),
        db.func.sum(Payment.amount).label('revenue')
    ).filter(Payment.status == 'paid'
    ).group_by(db.func.to_char(Payment.paid_at, 'YYYY-MM')).all()
    
    return render_template('finance.html', 
                         outstanding_invoices=outstanding_invoices,
                         monthly_revenue=monthly_revenue)

@main.route('/confirm/<int:appointment_id>')
def confirm_appointment(appointment_id):
    appointment = Appointment.query.get_or_404(appointment_id)
    return render_template('confirm.html', appointment=appointment)

# API Routes
@main.route('/api/patient/lookup')
def patient_lookup():
    civil_id = request.args.get('civil_id')
    if not civil_id:
        return jsonify({'error': 'Civil ID required'}), 400
    
    patient = Patient.query.filter_by(civil_id=civil_id).first()
    if patient:
        return jsonify({
            'exists': True,
            'id': patient.id,
            'full_name': patient.full_name,
            'phone': patient.phone,
            'dob': patient.dob.isoformat() if patient.dob else None,
            'gender': patient.gender
        })
    else:
        return jsonify({'exists': False})

@main.route('/api/patients', methods=['POST'])
def create_patient():
    data = request.get_json()
    
    # Check if patient already exists
    existing = Patient.query.filter_by(civil_id=data['civil_id']).first()
    if existing:
        return jsonify({'error': 'Patient with this Civil ID already exists'}), 400
    
    patient = Patient(
        civil_id=data['civil_id'],
        full_name=data['full_name'],
        phone=data.get('phone'),
        dob=datetime.strptime(data['dob'], '%Y-%m-%d').date() if data.get('dob') else None,
        gender=data.get('gender')
    )
    
    db.session.add(patient)
    db.session.commit()
    
    return jsonify({'id': patient.id, 'message': 'Patient created successfully'})

@main.route('/api/appointments', methods=['POST'])
def create_appointment():
    data = request.get_json()
    
    # Parse datetime
    start_time = datetime.fromisoformat(data['start'])
    end_time = start_time + timedelta(minutes=30)  # 30-minute slots
    
    # Check availability
    conflicting = Appointment.query.filter(
        Appointment.start < end_time,
        Appointment.end > start_time
    ).first()
    
    if conflicting:
        return jsonify({'error': 'Time slot not available'}), 400
    
    appointment = Appointment(
        patient_id=data['patient_id'],
        service_id=data['service_id'],
        start=start_time,
        end=end_time,
        notes=data.get('notes', '')
    )
    
    db.session.add(appointment)
    db.session.commit()
    
    # Create Google Calendar event
    try:
        patient = Patient.query.get(data['patient_id'])
        service = Service.query.get(data['service_id'])
        
        event_id = create_calendar_event(
            summary=f"{service.name_en} — {patient.full_name}",
            start_time=start_time,
            end_time=end_time,
            description=f"Patient: {patient.full_name}\nPhone: {patient.phone}\nService: {service.name_en}"
        )
        
        if event_id:
            appointment.gcal_event_id = event_id
            db.session.commit()
    except Exception as e:
        print(f"Error creating calendar event: {e}")
    
    return jsonify({'id': appointment.id, 'message': 'Appointment created successfully'})

@main.route('/api/visits', methods=['POST'])
@login_required
def create_visit():
    data = request.get_json()
    
    visit = Visit(
        patient_id=data['patient_id'],
        service_summary=data['service_summary'],
        doctor_notes=data.get('doctor_notes', '')
    )
    
    db.session.add(visit)
    db.session.commit()
    
    return jsonify({'id': visit.id, 'message': 'Visit recorded successfully'})

@main.route('/api/invoices', methods=['POST'])
@login_required
def create_invoice():
    data = request.get_json()
    
    # Calculate total from services
    service_ids = data['services']
    services = Service.query.filter(Service.id.in_(service_ids)).all()
    total = sum(service.price for service in services)
    
    invoice = Invoice(
        patient_id=data['patient_id'],
        total=total
    )
    
    db.session.add(invoice)
    db.session.commit()
    
    return jsonify({'id': invoice.id, 'total': total, 'message': 'Invoice created successfully'})

@main.route('/api/payments', methods=['POST'])
@login_required
def create_payment():
    data = request.get_json()
    
    payment = Payment(
        invoice_id=data['invoice_id'],
        amount=data['amount'],
        method=data.get('method', 'cash')
    )
    
    db.session.add(payment)
    
    # Update invoice status
    invoice = Invoice.query.get(data['invoice_id'])
    total_paid = sum(p.amount for p in invoice.payments) + data['amount']
    
    if total_paid >= invoice.total:
        invoice.status = 'PAID'
    elif total_paid > 0:
        invoice.status = 'PARTIAL'
    
    db.session.commit()
    
    return jsonify({'id': payment.id, 'message': 'Payment recorded successfully'})

@main.route('/api/check-availability')
def check_availability():
    date_str = request.args.get('date')
    if not date_str:
        return jsonify({'error': 'Date required'}), 400
    
    date = datetime.strptime(date_str, '%Y-%m-%d').date()
    
    # Get all appointments for the day
    appointments = Appointment.query.filter(
        db.func.date(Appointment.start) == date
    ).all()
    
    # Generate available slots (09:00-21:00, 30-minute slots)
    available_slots = []
    start_hour = 9
    end_hour = 21
    
    for hour in range(start_hour, end_hour):
        for minute in [0, 30]:
            slot_time = datetime.combine(date, datetime.min.time().replace(hour=hour, minute=minute))
            
            # Check if slot is available
            is_available = not any(
                appt.start <= slot_time < appt.end for appt in appointments
            )
            
            if is_available:
                available_slots.append(slot_time.strftime('%H:%M'))
    
    return jsonify({'available_slots': available_slots})

@main.route('/set_language/<language>')
def set_language(language):
    session['language'] = language
    return redirect(request.referrer or url_for('main.index'))
