"""
Seed data for the Dental Clinic Management System
Populates the database with initial services and sample data
"""
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash
from models import Service, Patient, User, Appointment
from app import db

def seed_database():
    """Seed the database with initial data"""
    try:
        # Create default services
        services_data = [
            {'name_en': 'Dental Cleaning', 'name_ar': 'تنظيف الأسنان', 'price': 25.0},
            {'name_en': 'Teeth Scaling', 'name_ar': 'تقليح الأسنان', 'price': 15.0},
            {'name_en': 'Tooth Whitening', 'name_ar': 'تبييض الأسنان', 'price': 150.0},
            {'name_en': 'Root Canal Treatment', 'name_ar': 'علاج عصب السن', 'price': 90.0},
            {'name_en': 'Tooth Filling', 'name_ar': 'حشو الأسنان', 'price': 35.0},
            {'name_en': 'Tooth Extraction', 'name_ar': 'خلع الأسنان', 'price': 40.0},
            {'name_en': 'Dental Crown', 'name_ar': 'تاج الأسنان', 'price': 200.0},
            {'name_en': 'Dental Bridge', 'name_ar': 'جسر الأسنان', 'price': 300.0},
            {'name_en': 'Dental Implant', 'name_ar': 'زراعة الأسنان', 'price': 500.0},
            {'name_en': 'Orthodontic Consultation', 'name_ar': 'استشارة تقويم الأسنان', 'price': 50.0},
            {'name_en': 'Braces Installation', 'name_ar': 'تركيب التقويم', 'price': 800.0},
            {'name_en': 'Periodontal Treatment', 'name_ar': 'علاج اللثة', 'price': 120.0},
            {'name_en': 'Emergency Treatment', 'name_ar': 'علاج طوارئ', 'price': 75.0},
            {'name_en': 'Dental X-Ray', 'name_ar': 'أشعة سينية للأسنان', 'price': 20.0},
            {'name_en': 'Fluoride Treatment', 'name_ar': 'علاج الفلورايد', 'price': 30.0}
        ]

        for service_data in services_data:
            existing_service = Service.query.filter_by(name_en=service_data['name_en']).first()
            if not existing_service:
                service = Service(**service_data)
                db.session.add(service)
                print(f"Added service: {service_data['name_en']}")

        # Create default admin user if not exists
        admin_user = User.query.filter_by(username='admin').first()
        if not admin_user:
            admin_user = User(
                username='admin',
                email='admin@dentalclinic.com',
                password_hash=generate_password_hash('admin123'),
                role='admin'
            )
            db.session.add(admin_user)
            print("Added default admin user")

        # Create sample staff user
        staff_user = User.query.filter_by(username='staff').first()
        if not staff_user:
            staff_user = User(
                username='staff',
                email='staff@dentalclinic.com',
                password_hash=generate_password_hash('staff123'),
                role='staff'
            )
            db.session.add(staff_user)
            print("Added sample staff user")

        # Create sample patient for demonstration
        sample_patient = Patient.query.filter_by(civil_id='123456789').first()
        if not sample_patient:
            sample_patient = Patient(
                civil_id='123456789',
                full_name='Ahmed Al-Rashid',
                phone='+965-99887766',
                dob=datetime(1985, 5, 15).date(),
                gender='male'
            )
            db.session.add(sample_patient)
            db.session.flush()  # Flush to get the patient ID
            print(f"Added sample patient: {sample_patient.full_name}")

            # Create a sample appointment for the patient
            cleaning_service = Service.query.filter_by(name_en='Dental Cleaning').first()
            if cleaning_service:
                # Create appointment for tomorrow at 10:00 AM
                tomorrow = datetime.now() + timedelta(days=1)
                appointment_time = tomorrow.replace(hour=10, minute=0, second=0, microsecond=0)
                
                sample_appointment = Appointment(
                    patient_id=sample_patient.id,
                    service_id=cleaning_service.id,
                    start=appointment_time,
                    end=appointment_time + timedelta(minutes=30),
                    notes='Regular dental cleaning appointment',
                    status='scheduled'
                )
                db.session.add(sample_appointment)
                print(f"Added sample appointment for {sample_patient.full_name}")

        # Commit all changes
        db.session.commit()
        print("Database seeded successfully!")
        
        # Print summary
        print("\n=== SEED DATA SUMMARY ===")
        print(f"Services: {Service.query.count()}")
        print(f"Users: {User.query.count()}")
        print(f"Patients: {Patient.query.count()}")
        print(f"Appointments: {Appointment.query.count()}")
        print("\n=== DEFAULT CREDENTIALS ===")
        print("Admin User: admin / admin123")
        print("Staff User: staff / staff123")
        print("\n=== SAMPLE DATA ===")
        print("Sample Patient: Ahmed Al-Rashid (Civil ID: 123456789)")
        print("Sample Service: Dental Cleaning ($25.00)")

    except Exception as e:
        db.session.rollback()
        print(f"Error seeding database: {e}")
        raise e

def clear_database():
    """Clear all data from the database (use with caution)"""
    try:
        # Delete in reverse order of dependencies
        db.session.query(Appointment).delete()
        db.session.query(Patient).delete()
        db.session.query(Service).delete()
        db.session.query(User).delete()
        
        db.session.commit()
        print("Database cleared successfully!")
        
    except Exception as e:
        db.session.rollback()
        print(f"Error clearing database: {e}")
        raise e

if __name__ == '__main__':
    from app import app
    
    with app.app_context():
        print("Seeding database...")
        seed_database()
