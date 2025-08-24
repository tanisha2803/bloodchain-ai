import pandas as pd
import numpy as np
import logging
import io
from typing import Tuple, Dict, List, Any
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score, accuracy_score
import warnings
warnings.filterwarnings('ignore')

logger = logging.getLogger(__name__)

class CSVDataProcessor:
    """Real CSV data processing for blood donation data"""
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_columns = []
        self.target_column = None
        self.processed_data = None
        
    def load_and_analyze_csv(self, csv_content: str) -> Dict[str, Any]:
        """Load CSV content and perform real analysis"""
        try:
            # Parse CSV content from string
            df = pd.read_csv(io.StringIO(csv_content))
            logger.info(f"📊 CSV loaded: {len(df)} rows, {len(df.columns)} columns")
            
            # Store original data
            self.original_data = df.copy()
            
            # Perform real data analysis
            analysis = {
                'rows': int(len(df)),
                'columns': list(df.columns),
                'data_types': {col: str(df[col].dtype) for col in df.columns},
                'missing_values': {col: int(df[col].isnull().sum()) for col in df.columns},
                'numeric_columns': df.select_dtypes(include=[np.number]).columns.tolist(),
                'categorical_columns': df.select_dtypes(include=['object']).columns.tolist(),
                'sample_data': df.head(5).to_dict('records'),
                'statistics': self._compute_statistics(df),
                'data_quality_score': float(self._assess_data_quality(df))
            }
            
            logger.info(f"✅ CSV analysis completed. Quality score: {analysis['data_quality_score']:.2f}")
            return analysis
            
        except Exception as e:
            logger.error(f"❌ CSV analysis failed: {e}")
            return {'error': str(e)}
    
    def _compute_statistics(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Compute real statistical measures"""
        stats = {}
        
        # Numeric statistics
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            stats[col] = {
                'mean': float(df[col].mean()),
                'std': float(df[col].std()),
                'min': float(df[col].min()),
                'max': float(df[col].max()),
                'median': float(df[col].median())
            }
        
        # Categorical statistics
        categorical_cols = df.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            value_counts = df[col].value_counts()
            stats[col] = {
                'unique_values': int(value_counts.nunique()),
                'most_common': value_counts.index[0] if len(value_counts) > 0 else None,
                'most_common_count': int(value_counts.iloc[0]) if len(value_counts) > 0 else 0
            }
        
        return stats
    
    def _assess_data_quality(self, df: pd.DataFrame) -> float:
        """Assess overall data quality (0-1 scale)"""
        quality_score = 1.0
        
        # Penalize for missing values
        missing_ratio = df.isnull().sum().sum() / (len(df) * len(df.columns))
        quality_score -= missing_ratio * 0.3
        
        # Penalize for duplicate rows
        duplicate_ratio = df.duplicated().sum() / len(df)
        quality_score -= duplicate_ratio * 0.2
        
        # Penalize for low variance in numeric columns
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            if df[col].std() == 0:
                quality_score -= 0.1
        
        return max(0.0, quality_score)
    
    def prepare_for_ml(self, target_column: str, feature_columns: List[str] = None) -> Dict[str, Any]:
        """Prepare data for machine learning training"""
        try:
            if self.original_data is None:
                raise ValueError("No data loaded. Please load CSV first.")
            
            df = self.original_data.copy()
            
            # Set target column
            self.target_column = target_column
            if target_column not in df.columns:
                raise ValueError(f"Target column '{target_column}' not found in data")
            
            # Set feature columns
            if feature_columns is None:
                # Use all columns except target
                self.feature_columns = [col for col in df.columns if col != target_column]
            else:
                self.feature_columns = feature_columns
                # Verify all feature columns exist
                missing_cols = [col for col in feature_columns if col not in df.columns]
                if missing_cols:
                    raise ValueError(f"Feature columns not found: {missing_cols}")
            
            # Handle missing values
            df = self._handle_missing_values(df)
            
            # Encode categorical variables
            df = self._encode_categorical_variables(df)
            
            # Prepare features and target
            X = df[self.feature_columns].values
            y = df[target_column].values
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )
            
            # Scale features
            X_train_scaled = self.scaler.fit_transform(X_train)
            X_test_scaled = self.scaler.transform(X_test)
            
            # Store processed data
            self.processed_data = {
                'X_train': X_train_scaled,
                'X_test': X_test_scaled,
                'y_train': y_train,
                'y_test': y_test,
                'feature_names': self.feature_columns,
                'target_name': target_column,
                'scaler': self.scaler,
                'label_encoders': self.label_encoders
            }
            
            logger.info(f"✅ Data prepared for ML: {X_train_scaled.shape[0]} training samples, {X_test_scaled.shape[0]} test samples")
            
            return {
                'success': True,
                'training_samples': X_train_scaled.shape[0],
                'test_samples': X_test_scaled.shape[0],
                'features': len(self.feature_columns),
                'feature_names': self.feature_columns
            }
            
        except Exception as e:
            logger.error(f"❌ Data preparation failed: {e}")
            return {'success': False, 'error': str(e)}
    
    def _handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """Handle missing values in the dataset"""
        df_clean = df.copy()
        
        for col in df_clean.columns:
            if df_clean[col].isnull().sum() > 0:
                if df_clean[col].dtype in ['int64', 'float64']:
                    # Numeric: fill with median
                    df_clean[col].fillna(df_clean[col].median(), inplace=True)
                else:
                    # Categorical: fill with mode
                    mode_value = df_clean[col].mode()[0] if len(df_clean[col].mode()) > 0 else 'Unknown'
                    df_clean[col].fillna(mode_value, inplace=True)
        
        logger.info(f"🧹 Missing values handled for {df_clean.columns[df_clean.isnull().any()].tolist()}")
        return df_clean
    
    def _encode_categorical_variables(self, df: pd.DataFrame) -> pd.DataFrame:
        """Encode categorical variables for ML"""
        df_encoded = df.copy()
        
        for col in self.feature_columns:
            if df_encoded[col].dtype == 'object':
                # Create label encoder for this column
                le = LabelEncoder()
                df_encoded[col] = le.fit_transform(df_encoded[col].astype(str))
                self.label_encoders[col] = le
                logger.info(f"🔤 Encoded categorical column: {col} -> {len(le.classes_)} categories")
        
        return df_encoded
    
    def get_processed_data(self) -> Dict[str, Any]:
        """Get processed data for training"""
        if self.processed_data is None:
            raise ValueError("Data not prepared. Call prepare_for_ml() first.")
        return self.processed_data
    
    def get_feature_importance_analysis(self) -> Dict[str, Any]:
        """Analyze feature importance using correlation"""
        if self.processed_data is None:
            return {'error': 'Data not prepared'}
        
        try:
            df = self.original_data.copy()
            
            # Handle missing values and encode categorical
            df = self._handle_missing_values(df)
            df = self._encode_categorical_variables(df)
            
            # Calculate correlations with target
            correlations = {}
            for col in self.feature_columns:
                if col in df.columns:
                    corr = df[col].corr(df[self.target_column])
                    correlations[col] = abs(corr) if not pd.isna(corr) else 0.0
            
            # Sort by importance
            sorted_features = sorted(correlations.items(), key=lambda x: x[1], reverse=True)
            
            return {
                'feature_importance': dict(sorted_features),
                'top_features': [f[0] for f in sorted_features[:5]],
                'correlation_matrix': df[self.feature_columns + [self.target_column]].corr().to_dict()
            }
            
        except Exception as e:
            logger.error(f"❌ Feature importance analysis failed: {e}")
            return {'error': str(e)}
    
    def export_processed_data(self, filepath: str) -> bool:
        """Export processed data to file"""
        try:
            if self.processed_data is None:
                return False
            
            # Save processed data
            import pickle
            with open(filepath, 'wb') as f:
                pickle.dump(self.processed_data, f)
            
            logger.info(f"💾 Processed data exported to {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to export processed data: {e}")
            return False

# Global instance
csv_processor = CSVDataProcessor()
