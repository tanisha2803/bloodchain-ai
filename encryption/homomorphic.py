"""
Homomorphic Encryption Module for BloodChain AI
This is a simplified implementation for the hackathon demo.
In production, you would use libraries like PySEAL or TenSEAL.
"""

import numpy as np
import logging
import base64
import json
from typing import Union, List, Dict, Any

logger = logging.getLogger(__name__)

try:
    import tenseal as ts
    TENSEAL_AVAILABLE = True
    logger.info("✅ TenSEAL library imported successfully")
except ImportError:
    TENSEAL_AVAILABLE = False
    logger.warning("⚠️ TenSEAL not available, using simulation mode")

class HomomorphicEncryption:
    """Real Homomorphic Encryption implementation using TenSEAL"""
    
    def __init__(self):
        self.context = None
        self.public_key = None
        self.secret_key = None
        self.initialized = False
        
        if TENSEAL_AVAILABLE:
            self._initialize_tenseal()
        else:
            logger.warning("🔒 Running in simulation mode - install TenSEAL for real HE")
    
    def _initialize_tenseal(self):
        """Initialize TenSEAL context and keys"""
        try:
            # Create TenSEAL context with CKKS scheme
            self.context = ts.context(ts.SCHEME_TYPE.CKKS, poly_modulus_degree=8192, 
                                   coeff_mod_bit_sizes=[60, 40, 40, 60])
            self.context.global_scale = 2**40
            
            # Generate keys
            self.secret_key = self.context.secret_key()
            self.context.make_context_public()
            self.public_key = self.context
            
            self.initialized = True
            logger.info("🔐 TenSEAL context initialized successfully")
        except Exception as e:
            logger.error(f"❌ Failed to initialize TenSEAL: {e}")
            self.initialized = False
    
    def encrypt_data(self, data: Union[float, List[float], np.ndarray]) -> Union[str, List[str]]:
        """Encrypt data using homomorphic encryption"""
        if not self.initialized:
            return self._simulate_encryption(data)
        
        try:
            if isinstance(data, (int, float)):
                # Encrypt single value
                encrypted = ts.ckks_vector(self.context, [float(data)])
                return base64.b64encode(encrypted.serialize()).decode('utf-8')
            
            elif isinstance(data, (list, np.ndarray)):
                # Encrypt array of values
                data_array = np.array(data, dtype=float)
                encrypted = ts.ckks_vector(self.context, data_array)
                return base64.b64encode(encrypted.serialize()).decode('utf-8')
            
            else:
                logger.error(f"❌ Unsupported data type: {type(data)}")
                return None
                
        except Exception as e:
            logger.error(f"❌ Encryption failed: {e}")
            return self._simulate_encryption(data)
    
    def decrypt_data(self, encrypted_data: Union[str, List[str]]) -> Union[float, List[float]]:
        """Decrypt homomorphically encrypted data"""
        if not self.initialized:
            return self._simulate_decryption(encrypted_data)
        
        try:
            if isinstance(encrypted_data, str):
                # Decrypt single value
                encrypted_bytes = base64.b64decode(encrypted_data)
                encrypted_vector = ts.ckks_vector_from(self.context, encrypted_bytes)
                return float(encrypted_vector[0])
            
            elif isinstance(encrypted_data, list):
                # Decrypt array of values
                decrypted = []
                for enc_data in encrypted_data:
                    encrypted_bytes = base64.b64decode(enc_data)
                    encrypted_vector = ts.ckks_vector_from(self.context, encrypted_bytes)
                    decrypted.extend(encrypted_vector)
                return decrypted
            
            else:
                logger.error(f"❌ Unsupported encrypted data type: {type(encrypted_data)}")
                return None
                
        except Exception as e:
            logger.error(f"❌ Decryption failed: {e}")
            return self._simulate_decryption(encrypted_data)
    
    def add_encrypted(self, encrypted_a: str, encrypted_b: str) -> str:
        """Add two encrypted values homomorphically"""
        if not self.initialized:
            return self._simulate_homomorphic_operation(encrypted_a, encrypted_b, 'add')
        
        try:
            # Deserialize encrypted vectors
            enc_a_bytes = base64.b64decode(encrypted_a)
            enc_b_bytes = base64.b64decode(encrypted_b)
            
            vector_a = ts.ckks_vector_from(self.context, enc_a_bytes)
            vector_b = ts.ckks_vector_from(self.context, enc_b_bytes)
            
            # Perform homomorphic addition
            result = vector_a + vector_b
            
            # Serialize result
            return base64.b64encode(result.serialize()).decode('utf-8')
            
        except Exception as e:
            logger.error(f"❌ Homomorphic addition failed: {e}")
            return self._simulate_homomorphic_operation(encrypted_a, encrypted_b, 'add')
    
    def multiply_encrypted(self, encrypted_a: str, encrypted_b: str) -> str:
        """Multiply two encrypted values homomorphically"""
        if not self.initialized:
            return self._simulate_homomorphic_operation(encrypted_a, encrypted_b, 'multiply')
        
        try:
            # Deserialize encrypted vectors
            enc_a_bytes = base64.b64decode(encrypted_a)
            enc_b_bytes = base64.b64decode(encrypted_b)
            
            vector_a = ts.ckks_vector_from(self.context, enc_a_bytes)
            vector_b = ts.ckks_vector_from(self.context, enc_b_bytes)
            
            # Perform homomorphic multiplication
            result = vector_a * vector_b
            
            # Serialize result
            return base64.b64encode(result.serialize()).decode('utf-8')
            
        except Exception as e:
            logger.error(f"❌ Homomorphic multiplication failed: {e}")
            return self._simulate_homomorphic_operation(encrypted_a, encrypted_b, 'multiply')
    
    def compute_encrypted_mean(self, encrypted_data: List[str]) -> str:
        """Compute mean of encrypted values homomorphically"""
        if not self.initialized or not encrypted_data:
            return self._simulate_mean(encrypted_data)
        
        try:
            # Deserialize all encrypted vectors
            vectors = []
            for enc_data in encrypted_data:
                enc_bytes = base64.b64decode(enc_data)
                vector = ts.ckks_vector_from(self.context, enc_bytes)
                vectors.append(vector)
            
            # Sum all vectors
            total = vectors[0]
            for vector in vectors[1:]:
                total = total + vector
            
            # Divide by count (homomorphic division)
            count = len(vectors)
            result = total * (1.0 / count)
            
            return base64.b64encode(result.serialize()).decode('utf-8')
            
        except Exception as e:
            logger.error(f"❌ Encrypted mean computation failed: {e}")
            return self._simulate_mean(encrypted_data)
    
    def _simulate_encryption(self, data: Union[float, List[float], np.ndarray]) -> str:
        """Simulate encryption for demo purposes"""
        if isinstance(data, (int, float)):
            return base64.b64encode(f"SIM_ENC_{data}".encode()).decode('utf-8')
        elif isinstance(data, (list, np.ndarray)):
            return base64.b64encode(f"SIM_ENC_ARRAY_{len(data)}".encode()).decode('utf-8')
        return None
    
    def _simulate_decryption(self, encrypted_data: str) -> Union[float, List[float]]:
        """Simulate decryption for demo purposes"""
        try:
            decoded = base64.b64decode(encrypted_data).decode('utf-8')
            if decoded.startswith('SIM_ENC_'):
                value = decoded.replace('SIM_ENC_', '')
                if value.isdigit():
                    return float(value)
                elif 'ARRAY' in value:
                    size = int(value.split('_')[-1])
                    return [0.0] * size
            return 0.0
        except:
            return 0.0
    
    def _simulate_homomorphic_operation(self, enc_a: str, enc_b: str, operation: str) -> str:
        """Simulate homomorphic operations for demo purposes"""
        try:
            val_a = self._simulate_decryption(enc_a)
            val_b = self._simulate_decryption(enc_b)
            
            if operation == 'add':
                result = val_a + val_b
            elif operation == 'multiply':
                result = val_a * val_b
            else:
                result = val_a
            
            return self._simulate_encryption(result)
        except:
            return self._simulate_encryption(0.0)
    
    def _simulate_mean(self, encrypted_data: List[str]) -> str:
        """Simulate mean computation for demo purposes"""
        try:
            values = [self._simulate_decryption(enc) for enc in encrypted_data]
            if isinstance(values[0], list):
                # Handle array case
                return self._simulate_encryption([0.0] * len(values[0]))
            else:
                mean_val = sum(values) / len(values)
                return self._simulate_encryption(mean_val)
        except:
            return self._simulate_encryption(0.0)
    
    def get_status(self) -> Dict[str, Any]:
        """Get encryption system status"""
        return {
            'initialized': self.initialized,
            'tenseal_available': TENSEAL_AVAILABLE,
            'encryption_type': 'TenSEAL CKKS' if self.initialized else 'Simulation',
            'context_ready': self.context is not None,
            'keys_generated': self.secret_key is not None
        }

# Global instance for easy access
he_system = HomomorphicEncryption()
