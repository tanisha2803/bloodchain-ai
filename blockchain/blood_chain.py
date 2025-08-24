"""
Blockchain Integration for BloodChain AI
Tracks blood donations, donor contributions, and maintains transparency
"""

import json
import hashlib
import time
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

@dataclass
class BloodDonation:
    """Represents a blood donation transaction"""
    donation_id: str
    donor_id: str
    hospital_id: str
    blood_type: str
    units: int
    donation_date: str
    expiry_date: str
    status: str  # 'available', 'used', 'expired'
    transaction_hash: str
    timestamp: float

@dataclass
class DonorProfile:
    """Represents a donor's profile and contribution history"""
    donor_id: str
    name: str
    blood_type: str
    total_donations: int
    total_units: int
    last_donation_date: str
    gamification_score: int
    rewards_earned: List[str]

class BloodChain:
    """Blockchain-like system for tracking blood donations"""
    
    def __init__(self):
        self.chain = []
        self.pending_transactions = []
        self.donors = {}
        self.hospitals = {}
        self.donations = {}
        self.patients = {} # Added patients attribute
        
        # Create genesis block
        self.create_genesis_block()
        
        logger.info("BloodChain initialized with genesis block")
    
    def create_genesis_block(self):
        """Create the first block in the chain"""
        genesis_block = {
            'index': 0,
            'timestamp': time.time(),
            'transactions': [],
            'previous_hash': '0',
            'hash': self.calculate_hash(0, time.time(), [], '0')
        }
        
        self.chain.append(genesis_block)
    
    def calculate_hash(self, index: int, timestamp: float, transactions: List, previous_hash: str) -> str:
        """Calculate hash for a block"""
        block_string = json.dumps({
            'index': index,
            'timestamp': timestamp,
            'transactions': transactions,
            'previous_hash': previous_hash
        }, sort_keys=True)
        
        return hashlib.sha256(block_string.encode()).hexdigest()
    
    def add_donation(self, donor_id: str, hospital_id: str, blood_type: str, 
                     units: int, donor_name: str = "Anonymous") -> str:
        """
        Add a new blood donation to the blockchain
        
        Args:
            donor_id: Unique identifier for the donor
            hospital_id: Identifier for the hospital
            blood_type: Blood type (A+, A-, B+, B-, O+, O-, AB+, AB-)
            units: Number of blood units donated
            donor_name: Name of the donor (optional for privacy)
            
        Returns:
            Transaction hash of the donation
        """
        # Create donation record
        donation_id = f"DON_{int(time.time())}_{donor_id}"
        donation_date = datetime.now().isoformat()
        expiry_date = (datetime.now() + timedelta(days=42)).isoformat()  # Blood expires in 42 days
        
        donation = BloodDonation(
            donation_id=donation_id,
            donor_id=donor_id,
            hospital_id=hospital_id,
            blood_type=blood_type,
            units=units,
            donation_date=donation_date,
            expiry_date=expiry_date,
            status='available',
            transaction_hash='',
            timestamp=time.time()
        )
        
        # Store donation
        self.donations[donation_id] = donation
        
        # Create transaction
        transaction = {
            'type': 'blood_donation',
            'donation_id': donation_id,
            'donor_id': donor_id,
            'hospital_id': hospital_id,
            'blood_type': blood_type,
            'units': units,
            'donor_name': donor_name,
            'donation_date': donation_date,
            'expiry_date': expiry_date
        }
        
        # Add to pending transactions
        transaction_hash = self.add_transaction(transaction)
        donation.transaction_hash = transaction_hash
        
        # Update donor profile
        if donor_id in self.donors:
            self.donors[donor_id].total_donations += 1
            self.donors[donor_id].total_units += units
            self.donors[donor_id].last_donation_date = donation_date
            self.donors[donor_id].gamification_score += 10  # Points for donation
        
        logger.info(f"Blood donation added: {donation_id} ({units} units of {blood_type})")
        
        return donation_id

    def add_donor(self, donor_id: str, name: str, blood_type: str, age: int, 
                  contact: str, location: str) -> str:
        """
        Add a new donor to the blockchain
        
        Args:
            donor_id: Unique identifier for the donor
            name: Name of the donor
            blood_type: Blood type (A+, A-, B+, B-, O+, O-, AB+, AB-)
            age: Age of the donor
            contact: Contact information
            location: Location of the donor
            
        Returns:
            Donor ID
        """
        # Create donor profile
        donor = DonorProfile(
            donor_id=donor_id,
            name=name,
            blood_type=blood_type,
            total_donations=0,
            total_units=0,
            last_donation_date='',
            gamification_score=0,
            rewards_earned=[]
        )
        
        # Store donor
        self.donors[donor_id] = donor
        
        # Create transaction
        transaction = {
            'type': 'donor_registration',
            'donor_id': donor_id,
            'name': name,
            'blood_type': blood_type,
            'age': age,
            'contact': contact,
            'location': location,
            'registration_date': datetime.now().isoformat()
        }
        
        # Add to pending transactions
        self.add_transaction(transaction)
        
        logger.info(f"Donor registered: {donor_id} ({name})")
        
        return donor_id

    def add_patient(self, patient_id: str, name: str, blood_type: str, age: int,
                    condition: str, urgency: str, contact: str, location: str) -> str:
        """
        Add a new patient to the blockchain
        
        Args:
            patient_id: Unique identifier for the patient
            name: Name of the patient
            blood_type: Required blood type
            age: Age of the patient
            condition: Medical condition
            urgency: Urgency level (Low, Medium, High, Critical)
            contact: Emergency contact
            location: Hospital/location
            
        Returns:
            Patient ID
        """
        # Create patient record
        patient = {
            'patient_id': patient_id,
            'name': name,
            'blood_type': blood_type,
            'age': age,
            'condition': condition,
            'urgency': urgency,
            'contact': contact,
            'location': location,
            'registration_date': datetime.now().isoformat(),
            'status': 'active'
        }
        
        # Store patient
        self.patients[patient_id] = patient
        
        # Create transaction
        transaction = {
            'type': 'patient_registration',
            'patient_id': patient_id,
            'name': name,
            'blood_type': blood_type,
            'age': age,
            'condition': condition,
            'urgency': urgency,
            'contact': contact,
            'location': location,
            'registration_date': datetime.now().isoformat()
        }
        
        # Add to pending transactions
        self.add_transaction(transaction)
        
        logger.info(f"Patient registered: {patient_id} ({name}) - {condition}")
        
        return patient_id
    
    def mine_block(self) -> Dict:
        """Mine a new block with pending transactions"""
        if not self.pending_transactions:
            return None
        
        # Get last block
        last_block = self.chain[-1]
        
        # Create new block
        new_block = {
            'index': last_block['index'] + 1,
            'timestamp': time.time(),
            'transactions': self.pending_transactions.copy(),
            'previous_hash': last_block['hash'],
            'hash': ''
        }
        
        # Calculate hash
        new_block['hash'] = self.calculate_hash(
            new_block['index'],
            new_block['timestamp'],
            new_block['transactions'],
            new_block['previous_hash']
        )
        
        # Add to chain
        self.chain.append(new_block)
        
        # Clear pending transactions
        self.pending_transactions = []
        
        # Update transaction hashes
        for transaction in new_block['transactions']:
            if 'donation_id' in transaction:
                donation_id = transaction['donation_id']
                if donation_id in self.donations:
                    self.donations[donation_id].transaction_hash = new_block['hash']
        
        logger.info(f"Mined block {new_block['index']} with {len(new_block['transactions'])} transactions")
        
        return new_block
    
    def get_donor_profile(self, donor_id: str) -> Optional[DonorProfile]:
        """Get donor profile and contribution history"""
        return self.donors.get(donor_id)
    
    def get_available_blood(self, blood_type: str = None, hospital_id: str = None) -> List[BloodDonation]:
        """Get available blood donations matching criteria"""
        available = []
        
        for donation in self.donations.values():
            if donation.status != 'available':
                continue
            
            # Check if expired
            if datetime.fromisoformat(donation.expiry_date) < datetime.now():
                donation.status = 'expired'
                continue
            
            # Filter by blood type
            if blood_type and donation.blood_type != blood_type:
                continue
            
            # Filter by hospital
            if hospital_id and donation.hospital_id != hospital_id:
                continue
            
            available.append(donation)
        
        return available
    
    def use_blood(self, donation_id: str, patient_id: str, hospital_id: str) -> bool:
        """
        Mark blood donation as used
        
        Args:
            donation_id: ID of the donation to use
            patient_id: ID of the patient receiving blood
            hospital_id: ID of the hospital using the blood
            
        Returns:
            True if successful, False otherwise
        """
        if donation_id not in self.donations:
            return False
        
        donation = self.donations[donation_id]
        
        if donation.status != 'available':
            return False
        
        # Mark as used
        donation.status = 'used'
        
        # Add usage transaction
        usage_transaction = {
            'type': 'blood_usage',
            'donation_id': donation_id,
            'patient_id': patient_id,
            'hospital_id': hospital_id,
            'timestamp': time.time()
        }
        
        self.pending_transactions.append(usage_transaction)
        
        logger.info(f"Blood {donation_id} used for patient {patient_id} at {hospital_id}")
        
        return True
    
    def get_latest_block(self) -> Dict:
        """Get the latest block in the chain"""
        if self.chain:
            return self.chain[-1]
        return None
    
    def add_transaction(self, transaction: Dict) -> str:
        """Add a transaction to pending transactions"""
        transaction_hash = hashlib.sha256(
            json.dumps(transaction, sort_keys=True).encode()
        ).hexdigest()
        
        transaction['hash'] = transaction_hash
        transaction['timestamp'] = time.time()
        
        self.pending_transactions.append(transaction)
        logger.info(f"Transaction added: {transaction_hash}")
        
        return transaction_hash
    
    def get_chain_stats(self) -> Dict:
        """Get blockchain statistics"""
        total_donations = len(self.donations)
        available_blood = len([d for d in self.donations.values() if d.status == 'available'])
        used_blood = len([d for d in self.donations.values() if d.status == 'used'])
        expired_blood = len([d for d in self.donations.values() if d.status == 'expired'])
        
        total_donors = len(self.donors)
        total_units = sum(d.total_units for d in self.donors.values())
        
        return {
            'total_blocks': len(self.chain),
            'total_donations': total_donations,
            'available_blood': available_blood,
            'used_blood': used_blood,
            'expired_blood': expired_blood,
            'total_donors': total_donors,
            'total_units': total_units,
            'pending_transactions': len(self.pending_transactions)
        }
    
    def validate_chain(self) -> bool:
        """Validate the integrity of the blockchain"""
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i-1]
            
            # Check hash
            if current_block['hash'] != self.calculate_hash(
                current_block['index'],
                current_block['timestamp'],
                current_block['transactions'],
                current_block['previous_hash']
            ):
                return False
            
            # Check previous hash
            if current_block['previous_hash'] != previous_block['hash']:
                return False
        
        return True
    
    def export_chain(self, filepath: str):
        """Export blockchain data to JSON file"""
        try:
            data = {
                'chain': self.chain,
                'donors': {k: asdict(v) for k, v in self.donors.items()},
                'donations': {k: asdict(v) for k, v in self.donations.items()},
                'stats': self.get_chain_stats()
            }
            
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2)
            
            logger.info(f"Blockchain exported to {filepath}")
            
        except Exception as e:
            logger.error(f"Error exporting blockchain: {e}")
    
    def import_chain(self, filepath: str):
        """Import blockchain data from JSON file"""
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
            
            self.chain = data['chain']
            self.donors = {k: DonorProfile(**v) for k, v in data['donors'].items()}
            self.donations = {k: BloodDonation(**v) for k, v in data['donations'].items()}
            
            logger.info(f"Blockchain imported from {filepath}")
            
        except Exception as e:
            logger.error(f"Error importing blockchain: {e}")
    
    def mine_pending_transactions(self, *args, **kwargs) -> Dict:
        """Mine pending transactions (alias for mine_block)"""
        return self.mine_block()

# Global blockchain instance
blood_chain = BloodChain()

def get_blood_chain() -> BloodChain:
    """Get the global blood chain instance"""
    return blood_chain

