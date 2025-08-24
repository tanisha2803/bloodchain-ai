"""
Federated Learning Server for BloodChain AI
Coordinates training between multiple hospitals without sharing raw data
"""

import flwr as fl
import torch
import numpy as np
import logging
import json
import time
from typing import List, Tuple, Optional, Dict, Any
from collections import OrderedDict
import threading
import queue

# Import our custom modules
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.blood_demand_model import BloodDemandModel
from encryption.homomorphic import he_system
from encryption.ecc import HospitalCryptoManager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BloodChainFederatedServer:
    """Real Federated Learning Server for BloodChain AI"""
    
    def __init__(self, model: BloodDemandModel):
        self.model = model
        self.current_round = 0
        self.total_rounds = 10
        self.clients_connected = 0
        self.training_history = []
        self.current_weights = None
        self.server_status = "idle"
        self.encryption_status = he_system.get_status()
        
        # Initialize ECC for server
        self.ecc_manager = HospitalCryptoManager("SERVER")
        self.ecc_manager.initialize()
        
        # Training metrics
        self.round_metrics = {
            'loss': [],
            'accuracy': [],
            'client_count': [],
            'encryption_used': [],
            'training_time': []
        }
        
        logger.info("🏥 BloodChain Federated Server initialized")
        logger.info(f"🔐 Encryption status: {self.encryption_status}")
    
    def aggregate_fit(self, server_round: int, results, failures) -> Optional[Tuple[fl.common.Parameters, Dict[str, Any]]]:
        """Aggregate model weights from all participating hospitals"""
        if not results:
            logger.warning("⚠️ No results to aggregate")
            return None
        
        if failures:
            logger.warning(f"⚠️ {len(failures)} client failures")
        
        # Extract weights from successful clients
        weights_results = [r.parameters for r in results]
        client_metrics = [r.metrics for r in results if r.metrics]
        
        logger.info(f"🔄 Round {server_round}: Aggregating weights from {len(weights_results)} clients")
        
        # Perform federated averaging
        aggregated_weights = self._federated_average(weights_results)
        
        # Store current weights
        self.current_weights = aggregated_weights
        
        # Update training history
        round_info = {
            'round': server_round,
            'clients': len(weights_results),
            'failures': len(failures),
            'timestamp': time.time(),
            'client_metrics': client_metrics
        }
        self.training_history.append(round_info)
        
        # Update round metrics
        if client_metrics:
            avg_loss = np.mean([m.get('loss', 0) for m in client_metrics])
            avg_accuracy = np.mean([m.get('accuracy', 0) for m in client_metrics])
            self.round_metrics['loss'].append(avg_loss)
            self.round_metrics['accuracy'].append(avg_accuracy)
            self.round_metrics['client_count'].append(len(weights_results))
        
        self.current_round = server_round
        logger.info(f"✅ Round {server_round} completed. Aggregated weights shape: {len(aggregated_weights)}")
        
        return aggregated_weights, {}
    
    def aggregate_evaluate(self, server_round: int, results, failures) -> Optional[Tuple[float, Dict[str, Any]]]:
        """Aggregate evaluation results from clients"""
        if not results:
            return None
        
        # Aggregate losses
        losses = [r.loss for r in results]
        aggregated_loss = float(np.mean(losses))
        
        # Aggregate metrics
        metrics = {}
        if results and hasattr(results[0], 'metrics'):
            for key in results[0].metrics.keys():
                values = [r.metrics[key] for r in results if key in r.metrics]
                if values:
                    metrics[key] = float(np.mean(values))
        
        logger.info(f"📊 Round {server_round} evaluation - Loss: {aggregated_loss:.4f}, Metrics: {metrics}")
        
        return aggregated_loss, metrics
    
    def evaluate(self, server_round: int, parameters: fl.common.Parameters, config: Dict[str, Any]) -> Tuple[float, Dict[str, Any]]:
        """Evaluate the aggregated model on server-side test data"""
        # Set model parameters
        self.model.set_parameters(parameters)
        
        # For demo purposes, we'll use synthetic test data
        # In production, this would be a held-out test set
        test_features = np.random.randn(100, 10)  # 100 samples, 10 features
        test_labels = np.random.randint(0, 2, 100)  # Binary classification
        
        # Evaluate model
        self.model.eval()
        with torch.no_grad():
            outputs = self.model(torch.FloatTensor(test_features))
            predictions = (outputs > 0.5).float()
            accuracy = (predictions == torch.FloatTensor(test_labels)).float().mean().item()
            loss = torch.nn.functional.binary_cross_entropy(outputs, torch.FloatTensor(test_labels).float()).item()
        
        metrics = {
            'server_accuracy': accuracy,
            'server_loss': loss,
            'round': server_round
        }
        
        logger.info(f"🔍 Server evaluation - Loss: {loss:.4f}, Accuracy: {accuracy:.4f}")
        return loss, metrics
    
    def _federated_average(self, weights_list: List[fl.common.Parameters]) -> fl.common.Parameters:
        """Perform federated averaging of model weights"""
        if not weights_list:
            return None
        
        # Convert parameters to numpy arrays
        weights_arrays = []
        for weights in weights_list:
            weights_array = [np.array(w) for w in weights]
            weights_arrays.append(weights_array)
        
        # Average weights
        averaged_weights = []
        for weights_list_tuple in zip(*weights_arrays):
            averaged_weights.append(np.mean(weights_list_tuple, axis=0))
        
        # Convert back to flwr parameters
        return fl.common.ndarrays_to_parameters(averaged_weights)
    
    def get_server_status(self) -> Dict[str, Any]:
        """Get current server status"""
        return {
            'status': self.server_status,
            'current_round': self.current_round,
            'total_rounds': self.total_rounds,
            'clients_connected': self.clients_connected,
            'training_history': self.training_history,
            'round_metrics': self.round_metrics,
            'encryption_status': self.encryption_status,
            'ecc_status': {
                'initialized': self.ecc_manager.ecc_manager.private_key is not None,
                'public_key_available': self.ecc_manager.ecc_manager.public_key is not None
            }
        }
    
    def start_training(self, num_rounds: int = 10):
        """Start federated learning training"""
        self.total_rounds = num_rounds
        self.server_status = "training"
        self.current_round = 0
        self.training_history = []
        
        logger.info(f"🚀 Starting federated learning training for {num_rounds} rounds")
        
        # Start training in background thread
        training_thread = threading.Thread(target=self._run_training)
        training_thread.daemon = True
        training_thread.start()
    
    def _run_training(self):
        """Run federated learning training"""
        try:
            # Define strategy
            strategy = fl.server.strategy.FedAvg(
                min_fit_clients=2,
                min_evaluate_clients=2,
                min_available_clients=2,
                evaluate_fn=self.evaluate,
                on_fit_round_fn=self.aggregate_fit,
                on_evaluate_round_fn=self.aggregate_evaluate,
                initial_parameters=self.model.get_parameters(),
            )
            
            # Start server
            fl.server.start_server(
                server_address="0.0.0.0:8080",
                config=fl.server.ServerConfig(num_rounds=self.total_rounds),
                strategy=strategy
            )
            
        except Exception as e:
            logger.error(f"❌ Training failed: {e}")
            self.server_status = "error"
        finally:
            self.server_status = "completed"
            logger.info("🏁 Federated learning training completed")

def start_federated_server():
    """Start the federated learning server"""
    try:
        # Initialize model
        model = BloodDemandModel()
        
        # Create server
        server = BloodChainFederatedServer(model)
        
        # Start training
        server.start_training(num_rounds=10)
        
        logger.info("✅ Federated learning server started successfully")
        return server
        
    except Exception as e:
        logger.error(f"❌ Failed to start federated server: {e}")
        return None

if __name__ == "__main__":
    # Start the server
    server = start_federated_server()
    
    if server:
        logger.info("🏥 BloodChain Federated Learning Server is running on port 8080")
        logger.info("📱 Connect hospital clients to start training")
        
        # Keep server running
        try:
            while True:
                time.sleep(1)
                status = server.get_server_status()
                if status['status'] == 'completed':
                    logger.info("🎉 Training completed!")
                    break
        except KeyboardInterrupt:
            logger.info("🛑 Server stopped by user")
    else:
        logger.error("❌ Failed to start server")
