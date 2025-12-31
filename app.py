from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import hashlib
import json
from functools import wraps
import secrets

app = Flask(__name__)
app.config['SECRET_KEY'] = secrets.token_hex(32)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///budget_blockchain.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ==================== MODELS ====================

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # admin, auditor, citizen
    department = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Block(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    index = db.Column(db.Integer, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    data = db.Column(db.Text, nullable=False)
    previous_hash = db.Column(db.String(64), nullable=False)
    hash = db.Column(db.String(64), nullable=False, unique=True)
    nonce = db.Column(db.Integer, default=0)

class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    transaction_id = db.Column(db.String(64), unique=True, nullable=False)
    block_hash = db.Column(db.String(64), db.ForeignKey('block.hash'))
    department = db.Column(db.String(100), nullable=False)
    project_name = db.Column(db.String(200), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    purpose = db.Column(db.Text, nullable=False)
    beneficiary = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, approved, disbursed, completed
    digital_signature = db.Column(db.String(256), nullable=False)
    created_by = db.Column(db.String(80), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class SmartContract(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    contract_id = db.Column(db.String(64), unique=True, nullable=False)
    transaction_id = db.Column(db.String(64), db.ForeignKey('transaction.transaction_id'))
    conditions = db.Column(db.Text, nullable=False)  # JSON string of conditions
    milestones = db.Column(db.Text, nullable=False)  # JSON string of milestones
    current_milestone = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class AuditLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    action = db.Column(db.String(100), nullable=False)
    performed_by = db.Column(db.String(80), nullable=False)
    details = db.Column(db.Text)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

# ==================== BLOCKCHAIN LOGIC ====================

class Blockchain:
    @staticmethod
    def create_genesis_block():
        """Create the first block in the chain"""
        genesis_data = {
            'type': 'genesis',
            'message': 'Digital Public Asset Framework - Genesis Block',
            'timestamp': datetime.utcnow().isoformat()
        }
        genesis_hash = Blockchain.calculate_hash(0, '0', json.dumps(genesis_data), 0)
        
        genesis = Block(
            index=0,
            data=json.dumps(genesis_data),
            previous_hash='0',
            hash=genesis_hash,
            nonce=0
        )
        return genesis

    @staticmethod
    def calculate_hash(index, previous_hash, data, nonce):
        """Calculate SHA-256 hash of block"""
        value = f"{index}{previous_hash}{data}{nonce}"
        return hashlib.sha256(value.encode()).hexdigest()

    @staticmethod
    def proof_of_work(index, previous_hash, data, difficulty=4):
        """Simple proof of work algorithm"""
        nonce = 0
        while True:
            hash_result = Blockchain.calculate_hash(index, previous_hash, data, nonce)
            if hash_result[:difficulty] == '0' * difficulty:
                return nonce, hash_result
            nonce += 1

    @staticmethod
    def add_block(transaction_data):
        """Add a new block to the blockchain"""
        last_block = Block.query.order_by(Block.index.desc()).first()
        
        if not last_block:
            genesis = Blockchain.create_genesis_block()
            db.session.add(genesis)
            db.session.commit()
            last_block = genesis

        new_index = last_block.index + 1
        data = json.dumps(transaction_data)
        
        nonce, block_hash = Blockchain.proof_of_work(new_index, last_block.hash, data)
        
        new_block = Block(
            index=new_index,
            data=data,
            previous_hash=last_block.hash,
            hash=block_hash,
            nonce=nonce
        )
        
        db.session.add(new_block)
        db.session.commit()
        
        return new_block

    @staticmethod
    def verify_chain():
        """Verify integrity of the blockchain"""
        blocks = Block.query.order_by(Block.index).all()
        
        for i in range(1, len(blocks)):
            current = blocks[i]
            previous = blocks[i-1]
            
            # Verify hash
            calculated_hash = Blockchain.calculate_hash(
                current.index,
                current.previous_hash,
                current.data,
                current.nonce
            )
            
            if current.hash != calculated_hash:
                return False, f"Block {current.index} has invalid hash"
            
            # Verify chain linkage
            if current.previous_hash != previous.hash:
                return False, f"Block {current.index} is not properly linked"
        
        return True, "Blockchain is valid"

# ==================== AUTHENTICATION ====================

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'admin':
            return jsonify({'error': 'Unauthorized access'}), 403
        return f(*args, **kwargs)
    return decorated_function

# ==================== ROUTES ====================

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        user = User.query.filter_by(username=username, password_hash=password_hash).first()
        
        if user:
            session['user_id'] = user.id
            session['username'] = user.username
            session['role'] = user.role
            session['department'] = user.department
            
            # Log the login
            log = AuditLog(
                action='login',
                performed_by=username,
                details='User logged in successfully'
            )
            db.session.add(log)
            db.session.commit()
            
            return jsonify({'success': True, 'role': user.role})
        
        return jsonify({'success': False, 'message': 'Invalid credentials'}), 401
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    username = session.get('username', 'Unknown')
    
    # Log the logout
    log = AuditLog(
        action='logout',
        performed_by=username,
        details='User logged out'
    )
    db.session.add(log)
    db.session.commit()
    
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', 
                         username=session.get('username'),
                         role=session.get('role'))

@app.route('/api/transactions', methods=['GET', 'POST'])
@login_required
def transactions():
    if request.method == 'POST':
        data = request.get_json()
        
        # Create transaction
        transaction_id = hashlib.sha256(
            f"{data['department']}{data['project_name']}{datetime.utcnow().isoformat()}".encode()
        ).hexdigest()
        
        # Digital signature
        signature_data = f"{transaction_id}{data['amount']}{session['username']}"
        digital_signature = hashlib.sha256(signature_data.encode()).hexdigest()
        
        transaction = Transaction(
            transaction_id=transaction_id,
            department=data['department'],
            project_name=data['project_name'],
            amount=float(data['amount']),
            purpose=data['purpose'],
            beneficiary=data['beneficiary'],
            status='pending',
            digital_signature=digital_signature,
            created_by=session['username']
        )
        
        db.session.add(transaction)
        db.session.commit()
        
        # Add to blockchain
        block_data = {
            'type': 'transaction',
            'transaction_id': transaction_id,
            'department': data['department'],
            'project_name': data['project_name'],
            'amount': float(data['amount']),
            'purpose': data['purpose'],
            'beneficiary': data['beneficiary'],
            'created_by': session['username'],
            'timestamp': datetime.utcnow().isoformat()
        }
        
        block = Blockchain.add_block(block_data)
        transaction.block_hash = block.hash
        db.session.commit()
        
        # Log action
        log = AuditLog(
            action='transaction_created',
            performed_by=session['username'],
            details=f"Created transaction {transaction_id} for {data['project_name']}"
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'transaction_id': transaction_id,
            'block_hash': block.hash
        })
    
    # GET request - return transactions
    transactions = Transaction.query.order_by(Transaction.created_at.desc()).all()
    
    return jsonify([{
        'transaction_id': t.transaction_id,
        'department': t.department,
        'project_name': t.project_name,
        'amount': t.amount,
        'purpose': t.purpose,
        'beneficiary': t.beneficiary,
        'status': t.status,
        'created_by': t.created_by,
        'created_at': t.created_at.isoformat(),
        'block_hash': t.block_hash
    } for t in transactions])

@app.route('/api/transactions/<transaction_id>', methods=['GET'])
def get_transaction(transaction_id):
    transaction = Transaction.query.filter_by(transaction_id=transaction_id).first()
    
    if not transaction:
        return jsonify({'error': 'Transaction not found'}), 404
    
    return jsonify({
        'transaction_id': transaction.transaction_id,
        'department': transaction.department,
        'project_name': transaction.project_name,
        'amount': transaction.amount,
        'purpose': transaction.purpose,
        'beneficiary': transaction.beneficiary,
        'status': transaction.status,
        'digital_signature': transaction.digital_signature,
        'created_by': transaction.created_by,
        'created_at': transaction.created_at.isoformat(),
        'updated_at': transaction.updated_at.isoformat(),
        'block_hash': transaction.block_hash
    })

@app.route('/api/transactions/<transaction_id>/status', methods=['PUT'])
@login_required
def update_transaction_status(transaction_id):
    data = request.get_json()
    new_status = data.get('status')
    
    transaction = Transaction.query.filter_by(transaction_id=transaction_id).first()
    
    if not transaction:
        return jsonify({'error': 'Transaction not found'}), 404
    
    old_status = transaction.status
    transaction.status = new_status
    db.session.commit()
    
    # Add status update to blockchain
    block_data = {
        'type': 'status_update',
        'transaction_id': transaction_id,
        'old_status': old_status,
        'new_status': new_status,
        'updated_by': session['username'],
        'timestamp': datetime.utcnow().isoformat()
    }
    
    Blockchain.add_block(block_data)
    
    # Log action
    log = AuditLog(
        action='status_updated',
        performed_by=session['username'],
        details=f"Updated transaction {transaction_id} status from {old_status} to {new_status}"
    )
    db.session.add(log)
    db.session.commit()
    
    return jsonify({'success': True, 'new_status': new_status})

@app.route('/api/blockchain', methods=['GET'])
def get_blockchain():
    blocks = Block.query.order_by(Block.index).all()
    
    return jsonify([{
        'index': b.index,
        'timestamp': b.timestamp.isoformat(),
        'data': json.loads(b.data),
        'previous_hash': b.previous_hash,
        'hash': b.hash,
        'nonce': b.nonce
    } for b in blocks])

@app.route('/api/blockchain/verify', methods=['GET'])
def verify_blockchain():
    is_valid, message = Blockchain.verify_chain()
    return jsonify({'valid': is_valid, 'message': message})

@app.route('/api/smart-contracts', methods=['GET', 'POST'])
@login_required
def smart_contracts():
    if request.method == 'POST':
        data = request.get_json()
        
        contract_id = hashlib.sha256(
            f"{data['transaction_id']}{datetime.utcnow().isoformat()}".encode()
        ).hexdigest()
        
        contract = SmartContract(
            contract_id=contract_id,
            transaction_id=data['transaction_id'],
            conditions=json.dumps(data['conditions']),
            milestones=json.dumps(data['milestones']),
            current_milestone=0
        )
        
        db.session.add(contract)
        db.session.commit()
        
        # Log action
        log = AuditLog(
            action='contract_created',
            performed_by=session['username'],
            details=f"Created smart contract {contract_id}"
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify({'success': True, 'contract_id': contract_id})
    
    contracts = SmartContract.query.all()
    
    return jsonify([{
        'contract_id': c.contract_id,
        'transaction_id': c.transaction_id,
        'conditions': json.loads(c.conditions),
        'milestones': json.loads(c.milestones),
        'current_milestone': c.current_milestone,
        'is_active': c.is_active,
        'created_at': c.created_at.isoformat()
    } for c in contracts])

@app.route('/api/smart-contracts/<contract_id>/milestone', methods=['POST'])
@login_required
def update_milestone(contract_id):
    contract = SmartContract.query.filter_by(contract_id=contract_id).first()
    
    if not contract:
        return jsonify({'error': 'Contract not found'}), 404
    
    milestones = json.loads(contract.milestones)
    
    if contract.current_milestone < len(milestones) - 1:
        contract.current_milestone += 1
        
        # Auto-update transaction status
        transaction = Transaction.query.filter_by(transaction_id=contract.transaction_id).first()
        if transaction and contract.current_milestone == len(milestones) - 1:
            transaction.status = 'completed'
        
        db.session.commit()
        
        # Add to blockchain
        block_data = {
            'type': 'milestone_completed',
            'contract_id': contract_id,
            'milestone': contract.current_milestone,
            'milestone_name': milestones[contract.current_milestone],
            'updated_by': session['username'],
            'timestamp': datetime.utcnow().isoformat()
        }
        
        Blockchain.add_block(block_data)
        
        return jsonify({'success': True, 'current_milestone': contract.current_milestone})
    
    return jsonify({'error': 'All milestones completed'}), 400

@app.route('/api/audit-log', methods=['GET'])
@login_required
def get_audit_log():
    logs = AuditLog.query.order_by(AuditLog.timestamp.desc()).limit(100).all()
    
    return jsonify([{
        'action': l.action,
        'performed_by': l.performed_by,
        'details': l.details,
        'timestamp': l.timestamp.isoformat()
    } for l in logs])

@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    total_transactions = Transaction.query.count()
    total_amount = db.session.query(db.func.sum(Transaction.amount)).scalar() or 0
    total_blocks = Block.query.count()
    
    pending = Transaction.query.filter_by(status='pending').count()
    approved = Transaction.query.filter_by(status='approved').count()
    disbursed = Transaction.query.filter_by(status='disbursed').count()
    completed = Transaction.query.filter_by(status='completed').count()
    
    return jsonify({
        'total_transactions': total_transactions,
        'total_amount': float(total_amount),
        'total_blocks': total_blocks,
        'status_distribution': {
            'pending': pending,
            'approved': approved,
            'disbursed': disbursed,
            'completed': completed
        }
    })

# ==================== INITIALIZATION ====================

def init_db():
    """Initialize database with sample data"""
    with app.app_context():
        db.create_all()
        
        # Create genesis block if blockchain is empty
        if Block.query.count() == 0:
            genesis = Blockchain.create_genesis_block()
            db.session.add(genesis)
            db.session.commit()
        
        # Create default users if none exist
        if User.query.count() == 0:
            users = [
                User(
                    username='admin',
                    password_hash=hashlib.sha256('admin123'.encode()).hexdigest(),
                    role='admin',
                    department='Administration'
                ),
                User(
                    username='auditor',
                    password_hash=hashlib.sha256('auditor123'.encode()).hexdigest(),
                    role='auditor',
                    department='Audit Department'
                ),
                User(
                    username='citizen',
                    password_hash=hashlib.sha256('citizen123'.encode()).hexdigest(),
                    role='citizen',
                    department='Public'
                )
            ]
            
            for user in users:
                db.session.add(user)
            
            db.session.commit()

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)