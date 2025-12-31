"""
Unit tests for blockchain functionality
"""

import unittest
import json
from app import app, db, Blockchain, Block, Transaction, User
import hashlib

class BlockchainTestCase(unittest.TestCase):
    """Test cases for blockchain functionality"""
    
    def setUp(self):
        """Set up test environment"""
        app.config['TESTING'] = True
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.client = app.test_client()
        
        with app.app_context():
            db.create_all()
            
            # Create test user
            password_hash = hashlib.sha256('test123'.encode()).hexdigest()
            user = User(
                username='testuser',
                password_hash=password_hash,
                role='admin',
                department='Test Department'
            )
            db.session.add(user)
            db.session.commit()
    
    def tearDown(self):
        """Clean up after tests"""
        with app.app_context():
            db.session.remove()
            db.drop_all()
    
    def test_genesis_block_creation(self):
        """Test genesis block creation"""
        with app.app_context():
            genesis = Blockchain.create_genesis_block()
            
            self.assertEqual(genesis.index, 0)
            self.assertEqual(genesis.previous_hash, '0')
            self.assertIsNotNone(genesis.hash)
    
    def test_calculate_hash(self):
        """Test hash calculation"""
        hash1 = Blockchain.calculate_hash(0, '0', 'test data', 0)
        hash2 = Blockchain.calculate_hash(0, '0', 'test data', 0)
        hash3 = Blockchain.calculate_hash(0, '0', 'different data', 0)
        
        # Same inputs should produce same hash
        self.assertEqual(hash1, hash2)
        
        # Different inputs should produce different hash
        self.assertNotEqual(hash1, hash3)
    
    def test_proof_of_work(self):
        """Test proof of work algorithm"""
        with app.app_context():
            nonce, hash_result = Blockchain.proof_of_work(1, '0', 'test', difficulty=2)
            
            # Hash should start with required number of zeros
            self.assertTrue(hash_result.startswith('00'))
            self.assertIsInstance(nonce, int)
    
    def test_add_block(self):
        """Test adding a block to the chain"""
        with app.app_context():
            # Create genesis block first
            genesis = Blockchain.create_genesis_block()
            db.session.add(genesis)
            db.session.commit()
            
            # Add new block
            test_data = {'type': 'test', 'message': 'Test transaction'}
            new_block = Blockchain.add_block(test_data)
            
            self.assertEqual(new_block.index, 1)
            self.assertEqual(new_block.previous_hash, genesis.hash)
            self.assertIsNotNone(new_block.hash)
    
    def test_verify_chain_valid(self):
        """Test blockchain verification with valid chain"""
        with app.app_context():
            # Create genesis
            genesis = Blockchain.create_genesis_block()
            db.session.add(genesis)
            db.session.commit()
            
            # Add blocks
            for i in range(3):
                data = {'type': 'test', 'index': i}
                Blockchain.add_block(data)
            
            is_valid, message = Blockchain.verify_chain()
            self.assertTrue(is_valid)
    
    def test_verify_chain_invalid(self):
        """Test blockchain verification with tampered chain"""
        with app.app_context():
            # Create genesis
            genesis = Blockchain.create_genesis_block()
            db.session.add(genesis)
            db.session.commit()
            
            # Add blocks
            block1 = Blockchain.add_block({'type': 'test', 'data': 'block1'})
            block2 = Blockchain.add_block({'type': 'test', 'data': 'block2'})
            
            # Tamper with block data
            block1.data = json.dumps({'type': 'test', 'data': 'tampered'})
            db.session.commit()
            
            is_valid, message = Blockchain.verify_chain()
            self.assertFalse(is_valid)
    
    def test_transaction_creation(self):
        """Test transaction creation and signing"""
        with app.app_context():
            transaction_data = {
                'department': 'Test Dept',
                'project_name': 'Test Project',
                'amount': 1000000,
                'purpose': 'Testing',
                'beneficiary': 'Test Beneficiary'
            }
            
            transaction_id = hashlib.sha256(
                f"{transaction_data['department']}{transaction_data['project_name']}test".encode()
            ).hexdigest()
            
            signature_data = f"{transaction_id}{transaction_data['amount']}testuser"
            digital_signature = hashlib.sha256(signature_data.encode()).hexdigest()
            
            transaction = Transaction(
                transaction_id=transaction_id,
                department=transaction_data['department'],
                project_name=transaction_data['project_name'],
                amount=transaction_data['amount'],
                purpose=transaction_data['purpose'],
                beneficiary=transaction_data['beneficiary'],
                digital_signature=digital_signature,
                created_by='testuser'
            )
            
            db.session.add(transaction)
            db.session.commit()
            
            # Verify transaction was created
            saved_transaction = Transaction.query.filter_by(transaction_id=transaction_id).first()
            self.assertIsNotNone(saved_transaction)
            self.assertEqual(saved_transaction.amount, 1000000)
    
    def test_login_success(self):
        """Test successful login"""
        response = self.client.post('/login', 
            json={'username': 'testuser', 'password': 'test123'},
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        self.assertEqual(data['role'], 'admin')
    
    def test_login_failure(self):
        """Test failed login with wrong credentials"""
        response = self.client.post('/login',
            json={'username': 'testuser', 'password': 'wrongpassword'},
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 401)
        data = json.loads(response.data)
        self.assertFalse(data['success'])
    
    def test_blockchain_immutability(self):
        """Test that blockchain data cannot be easily modified"""
        with app.app_context():
            # Create genesis
            genesis = Blockchain.create_genesis_block()
            db.session.add(genesis)
            db.session.commit()
            
            # Add block
            original_data = {'type': 'test', 'amount': 1000}
            block = Blockchain.add_block(original_data)
            original_hash = block.hash
            
            # Attempt to modify data
            block.data = json.dumps({'type': 'test', 'amount': 9999})
            db.session.commit()
            
            # Hash should no longer be valid
            calculated_hash = Blockchain.calculate_hash(
                block.index,
                block.previous_hash,
                block.data,
                block.nonce
            )
            
            self.assertNotEqual(original_hash, calculated_hash)
            
            # Blockchain verification should fail
            is_valid, _ = Blockchain.verify_chain()
            self.assertFalse(is_valid)

class APITestCase(unittest.TestCase):
    """Test cases for API endpoints"""
    
    def setUp(self):
        """Set up test environment"""
        app.config['TESTING'] = True
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.client = app.test_client()
        
        with app.app_context():
            db.create_all()
            
            # Create test user
            password_hash = hashlib.sha256('test123'.encode()).hexdigest()
            user = User(
                username='testuser',
                password_hash=password_hash,
                role='admin',
                department='Test Department'
            )
            db.session.add(user)
            
            # Create genesis block
            genesis = Blockchain.create_genesis_block()
            db.session.add(genesis)
            
            db.session.commit()
    
    def tearDown(self):
        """Clean up after tests"""
        with app.app_context():
            db.session.remove()
            db.drop_all()
    
    def login(self):
        """Helper method to login"""
        return self.client.post('/login',
            json={'username': 'testuser', 'password': 'test123'},
            content_type='application/json'
        )
    
    def test_statistics_endpoint(self):
        """Test statistics API endpoint"""
        response = self.client.get('/api/statistics')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('total_transactions', data)
        self.assertIn('total_amount', data)
        self.assertIn('total_blocks', data)
    
    def test_blockchain_endpoint(self):
        """Test blockchain API endpoint"""
        response = self.client.get('/api/blockchain')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIsInstance(data, list)
        self.assertGreater(len(data), 0)  # Should have at least genesis block
    
    def test_verify_blockchain_endpoint(self):
        """Test blockchain verification endpoint"""
        response = self.client.get('/api/blockchain/verify')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('valid', data)
        self.assertIn('message', data)

def run_tests():
    """Run all tests"""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test cases
    suite.addTests(loader.loadTestsFromTestCase(BlockchainTestCase))
    suite.addTests(loader.loadTestsFromTestCase(APITestCase))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()

if __name__ == '__main__':
    success = run_tests()
    exit(0 if success else 1)