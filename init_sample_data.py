"""
Initialize database with sample data for demonstration
"""

from app import app, db, User, Transaction, Blockchain, AuditLog
import hashlib
from datetime import datetime, timedelta
import random

def create_sample_transactions():
    """Create sample transactions for demonstration"""
    
    departments = [
        'Health Department',
        'Education Department', 
        'Infrastructure Department',
        'Agriculture Department',
        'Public Works Department'
    ]
    
    projects = {
        'Health Department': [
            'Primary Health Center Construction',
            'Medical Equipment Procurement',
            'Rural Hospital Upgrade',
            'Ambulance Fleet Expansion'
        ],
        'Education Department': [
            'School Building Construction',
            'Digital Classroom Setup',
            'Teacher Training Program',
            'Student Scholarship Fund'
        ],
        'Infrastructure Department': [
            'Highway Construction Project',
            'Bridge Repair and Maintenance',
            'Street Lighting Installation',
            'Water Supply Pipeline'
        ],
        'Agriculture Department': [
            'Irrigation System Development',
            'Farm Equipment Subsidy',
            'Crop Insurance Program',
            'Agricultural Training Center'
        ],
        'Public Works Department': [
            'Park Development Project',
            'Public Toilet Construction',
            'Market Complex Renovation',
            'Community Center Building'
        ]
    }
    
    beneficiaries = [
        'State Infrastructure Corporation',
        'Municipal Corporation',
        'District Administration',
        'Public Health Authority',
        'Education Board',
        'Agriculture Cooperative Society'
    ]
    
    purposes = [
        'To improve public infrastructure and facilities',
        'To enhance service delivery to citizens',
        'To modernize existing facilities',
        'To support rural development initiatives',
        'To implement government welfare schemes',
        'To upgrade technology and equipment'
    ]
    
    statuses = ['pending', 'approved', 'disbursed', 'completed']
    
    print("Creating sample transactions...")
    
    with app.app_context():
        # Create 15 sample transactions
        for i in range(15):
            dept = random.choice(departments)
            project = random.choice(projects[dept])
            amount = random.randint(50, 5000) * 100000  # 5 lakhs to 50 crores
            
            transaction_id = hashlib.sha256(
                f"{dept}{project}{datetime.utcnow().isoformat()}{i}".encode()
            ).hexdigest()
            
            signature_data = f"{transaction_id}{amount}admin"
            digital_signature = hashlib.sha256(signature_data.encode()).hexdigest()
            
            # Vary the creation date
            created_at = datetime.utcnow() - timedelta(days=random.randint(1, 30))
            
            transaction = Transaction(
                transaction_id=transaction_id,
                department=dept,
                project_name=project,
                amount=amount,
                purpose=random.choice(purposes),
                beneficiary=random.choice(beneficiaries),
                status=random.choice(statuses),
                digital_signature=digital_signature,
                created_by='admin',
                created_at=created_at
            )
            
            db.session.add(transaction)
            db.session.flush()
            
            # Add to blockchain
            block_data = {
                'type': 'transaction',
                'transaction_id': transaction_id,
                'department': dept,
                'project_name': project,
                'amount': amount,
                'created_by': 'admin',
                'timestamp': created_at.isoformat()
            }
            
            block = Blockchain.add_block(block_data)
            transaction.block_hash = block.hash
            
            # Add audit log
            log = AuditLog(
                action='transaction_created',
                performed_by='admin',
                details=f"Sample transaction created: {project}",
                timestamp=created_at
            )
            db.session.add(log)
            
            print(f"  Created: {project} - ₹{amount/10000000:.2f}Cr - {transaction.status}")
        
        db.session.commit()
        print(f"\n✓ Successfully created 15 sample transactions!")

def create_sample_users():
    """Create additional sample users"""
    
    sample_users = [
        {
            'username': 'dept_health',
            'password': 'health123',
            'role': 'admin',
            'department': 'Health Department'
        },
        {
            'username': 'dept_education',
            'password': 'edu123',
            'role': 'admin',
            'department': 'Education Department'
        },
        {
            'username': 'auditor_general',
            'password': 'audit123',
            'role': 'auditor',
            'department': 'Audit General Office'
        },
        {
            'username': 'public_viewer',
            'password': 'public123',
            'role': 'citizen',
            'department': 'Public'
        }
    ]
    
    print("\nCreating additional users...")
    
    with app.app_context():
        for user_data in sample_users:
            # Check if user already exists
            existing = User.query.filter_by(username=user_data['username']).first()
            if existing:
                print(f"  User {user_data['username']} already exists, skipping...")
                continue
            
            password_hash = hashlib.sha256(user_data['password'].encode()).hexdigest()
            
            user = User(
                username=user_data['username'],
                password_hash=password_hash,
                role=user_data['role'],
                department=user_data['department']
            )
            
            db.session.add(user)
            print(f"  Created user: {user_data['username']} ({user_data['role']})")
        
        db.session.commit()
        print("✓ Users created successfully!")

def display_statistics():
    """Display current database statistics"""
    with app.app_context():
        users = User.query.count()
        transactions = Transaction.query.count()
        blocks = db.session.query(db.func.count(db.distinct(db.text('block.id')))).scalar()
        total_amount = db.session.query(db.func.sum(Transaction.amount)).scalar() or 0
        
        print("\n" + "="*60)
        print("DATABASE STATISTICS")
        print("="*60)
        print(f"Total Users: {users}")
        print(f"Total Transactions: {transactions}")
        print(f"Total Blocks: {blocks}")
        print(f"Total Budget: ₹{total_amount/10000000:.2f} Crores")
        print("="*60 + "\n")

def verify_blockchain_integrity():
    """Verify the blockchain is valid"""
    print("Verifying blockchain integrity...")
    with app.app_context():
        is_valid, message = Blockchain.verify_chain()
        if is_valid:
            print(f"✓ {message}")
        else:
            print(f"✗ {message}")

if __name__ == '__main__':
    print("\n" + "="*60)
    print("DIGITAL PUBLIC ASSET FRAMEWORK - SAMPLE DATA INITIALIZATION")
    print("="*60 + "\n")
    
    try:
        # Create sample users
        create_sample_users()
        
        # Create sample transactions
        create_sample_transactions()
        
        # Display statistics
        display_statistics()
        
        # Verify blockchain
        verify_blockchain_integrity()
        
        print("\n✓ Sample data initialization completed successfully!")
        print("\nYou can now login with these credentials:")
        print("-" * 60)
        print("Username: admin | Password: admin123 (Administrator)")
        print("Username: dept_health | Password: health123 (Health Dept)")
        print("Username: auditor_general | Password: audit123 (Auditor)")
        print("Username: public_viewer | Password: public123 (Citizen)")
        print("-" * 60)
        
    except Exception as e:
        print(f"\n✗ Error occurred: {str(e)}")
        import traceback
        traceback.print_exc()