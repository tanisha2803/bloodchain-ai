"""
Blood Demand Prediction Model using Neural Networks
Predicts blood demand based on temporal, environmental, and medical factors
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
from collections import OrderedDict
from typing import List, Tuple

class BloodDemandModel(nn.Module):
    """Neural Network for Blood Demand Prediction"""
    
    def __init__(self, input_size: int = 10, hidden_size: int = 64, dropout: float = 0.2):
        super(BloodDemandModel, self).__init__()
        
        self.input_size = input_size
        self.hidden_size = hidden_size
        
        # Feature extraction layers
        self.feature_extractor = nn.Sequential(
            nn.Linear(input_size, hidden_size),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_size, hidden_size // 2),
            nn.ReLU(),
            nn.Dropout(dropout)
        )
        
        # Temporal attention mechanism
        self.temporal_attention = nn.MultiheadAttention(
            embed_dim=hidden_size // 2,
            num_heads=4,
            dropout=dropout,
            batch_first=True
        )
        
        # Output layers
        self.output_layers = nn.Sequential(
            nn.Linear(hidden_size // 2, hidden_size // 4),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_size // 4, 1)
        )
        
        # Initialize weights
        self._initialize_weights()
    
    def _initialize_weights(self):
        """Initialize model weights using Xavier initialization"""
        for module in self.modules():
            if isinstance(module, nn.Linear):
                nn.init.xavier_uniform_(module.weight)
                if module.bias is not None:
                    nn.init.zeros_(module.bias)
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Forward pass through the model
        
        Args:
            x: Input tensor of shape (batch_size, input_size)
            
        Returns:
            Predicted blood demand
        """
        # Feature extraction
        features = self.feature_extractor(x)  # (batch_size, hidden_size // 2)
        
        # Add sequence dimension for attention (batch_size, 1, hidden_size // 2)
        features = features.unsqueeze(1)
        
        # Apply temporal attention
        attended_features, _ = self.temporal_attention(
            features, features, features
        )
        
        # Remove sequence dimension
        attended_features = attended_features.squeeze(1)
        
        # Output prediction
        output = self.output_layers(attended_features)
        
        # Ensure non-negative output (blood demand can't be negative)
        output = F.relu(output)
        
        return output
    
    def get_weights(self) -> List[np.ndarray]:
        """Get model weights as numpy arrays for federated learning"""
        return [param.cpu().detach().numpy() for param in self.parameters()]
    
    def set_weights(self, weights: List[np.ndarray]) -> None:
        """Set model weights from numpy arrays for federated learning"""
        params = list(self.parameters())
        
        for param, weight in zip(params, weights):
            param.data = torch.from_numpy(weight).to(param.device)
    
    def get_parameters(self):
        """Get model parameters as numpy arrays for Flower federated learning"""
        return [val.detach().cpu().numpy() for _, val in self.state_dict().items()]
    
    def set_parameters(self, parameters):
        """Set model parameters from numpy arrays for Flower federated learning"""
        params_dict = zip(self.state_dict().keys(), parameters)
        state_dict = OrderedDict({k: torch.tensor(v) for k, v in params_dict})
        self.load_state_dict(state_dict, strict=True)
    
    def predict_batch(self, features: torch.Tensor) -> torch.Tensor:
        """Predict blood demand for a batch of features"""
        self.eval()
        with torch.no_grad():
            return self.forward(features)
    
    def get_feature_importance(self, sample_features: torch.Tensor) -> List[float]:
        """Calculate feature importance using gradient-based attribution"""
        self.eval()
        sample_features.requires_grad_(True)
        
        # Forward pass
        output = self.forward(sample_features)
        
        # Backward pass to get gradients
        output.backward()
        
        # Get gradients w.r.t input features
        gradients = sample_features.grad
        
        # Calculate feature importance as absolute gradient values
        feature_importance = torch.abs(gradients).mean(dim=0).tolist()
        
        return feature_importance

class BloodDemandLSTM(nn.Module):
    """LSTM-based model for sequential blood demand prediction"""
    
    def __init__(self, input_size: int = 10, hidden_size: int = 64, num_layers: int = 2, dropout: float = 0.2):
        super(BloodDemandLSTM, self).__init__()
        
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        
        # LSTM layers
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            dropout=dropout if num_layers > 1 else 0,
            batch_first=True
        )
        
        # Output layer
        self.output_layer = nn.Sequential(
            nn.Linear(hidden_size, hidden_size // 2),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_size // 2, 1)
        )
        
        # Initialize weights
        self._initialize_weights()
    
    def _initialize_weights(self):
        """Initialize LSTM weights"""
        for name, param in self.named_parameters():
            if 'weight_ih' in name:
                nn.init.xavier_uniform_(param)
            elif 'weight_hh' in name:
                nn.init.orthogonal_(param)
            elif 'bias' in name:
                nn.init.zeros_(param)
    
    def forward(self, x: torch.Tensor, hidden: Tuple[torch.Tensor, torch.Tensor] = None) -> Tuple[torch.Tensor, Tuple[torch.Tensor, torch.Tensor]]:
        """
        Forward pass through LSTM
        
        Args:
            x: Input tensor of shape (batch_size, seq_len, input_size)
            hidden: Initial hidden state (h0, c0)
            
        Returns:
            Output predictions and final hidden state
        """
        # LSTM forward pass
        lstm_out, hidden = self.lstm(x, hidden)
        
        # Get last output
        last_output = lstm_out[:, -1, :]
        
        # Predict blood demand
        output = self.output_layer(last_output)
        output = F.relu(output)  # Ensure non-negative
        
        return output, hidden
    
    def init_hidden(self, batch_size: int, device: torch.device) -> Tuple[torch.Tensor, torch.Tensor]:
        """Initialize hidden state for LSTM"""
        h0 = torch.zeros(self.num_layers, batch_size, self.hidden_size).to(device)
        c0 = torch.zeros(self.num_layers, batch_size, self.hidden_size).to(device)
        return h0, c0

def create_model(model_type: str = "mlp", **kwargs) -> nn.Module:
    """Factory function to create different types of blood demand models"""
    
    if model_type.lower() == "mlp":
        return BloodDemandModel(**kwargs)
    elif model_type.lower() == "lstm":
        return BloodDemandLSTM(**kwargs)
    else:
        raise ValueError(f"Unknown model type: {model_type}")

def load_pretrained_model(model_path: str, model_type: str = "mlp") -> nn.Module:
    """Load a pretrained blood demand model"""
    model = create_model(model_type)
    model.load_state_dict(torch.load(model_path, map_location='cpu'))
    return model

def save_model(model: nn.Module, model_path: str) -> None:
    """Save a trained blood demand model"""
    torch.save(model.state_dict(), model_path)
