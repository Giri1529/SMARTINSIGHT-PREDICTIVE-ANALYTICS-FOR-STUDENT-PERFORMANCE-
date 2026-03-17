"""
Database module for Student Performance Risk Prediction System
Handles all database operations including schema creation, CRUD operations, and analytics
"""
import sqlite3
import os
import json
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from src.config import DATABASE_PATH, DATABASE_DIR
from src.exception import CustomException
import sys


class Database:
    """Database handler for student predictions and analytics"""
    
    def __init__(self, db_path: str = DATABASE_PATH):
        """Initialize database connection"""
        self.db_path = db_path
        # Ensure database directory exists
        os.makedirs(DATABASE_DIR, exist_ok=True)
        self.init_db()
    
    def get_connection(self) -> sqlite3.Connection:
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Enable column access by name
        return conn
    
    def init_db(self):
        """Initialize database schema"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Create predictions table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS predictions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    gender TEXT NOT NULL,
                    race_ethnicity TEXT NOT NULL,
                    parental_level_of_education TEXT NOT NULL,
                    lunch TEXT NOT NULL,
                    test_preparation_course TEXT NOT NULL,
                    reading_score REAL NOT NULL,
                    writting_score REAL NOT NULL,
                    predicted_math_score REAL NOT NULL,
                    risk_level TEXT NOT NULL,
                    confidence_score REAL,
                    model_version TEXT,
                    feature_importance TEXT,
                    shap_values TEXT,
                    department TEXT,
                    batch_id TEXT,
                    failure_reasons TEXT
                )
            ''')
            
            # Check if user_id column exists (for existing databases)
            cursor.execute("PRAGMA table_info(predictions)")
            columns = [info[1] for info in cursor.fetchall()]
            if 'user_id' not in columns:
                cursor.execute("ALTER TABLE predictions ADD COLUMN user_id INTEGER")
            
            # Create model metadata table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS model_metadata (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    version TEXT NOT NULL,
                    model_name TEXT NOT NULL,
                    training_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                    accuracy REAL,
                    precision_score REAL,
                    recall_score REAL,
                    f1_score REAL,
                    training_samples INTEGER,
                    features_used TEXT,
                    hyperparameters TEXT
                )
            ''')
            
            # Create analytics summary table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS analytics_summary (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date DATE DEFAULT CURRENT_DATE,
                    total_predictions INTEGER DEFAULT 0,
                    high_risk_count INTEGER DEFAULT 0,
                    medium_risk_count INTEGER DEFAULT 0,
                    low_risk_count INTEGER DEFAULT 0,
                    avg_predicted_score REAL,
                    avg_reading_score REAL,
                    avg_writing_score REAL
                )
            ''')
            
            # Create bulk predictions table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS bulk_predictions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    batch_id TEXT UNIQUE NOT NULL,
                    filename TEXT NOT NULL,
                    uploaded_by TEXT,
                    upload_date DATETIME DEFAULT CURRENT_TIMESTAMP,
                    total_students INTEGER,
                    predicted_pass INTEGER,
                    predicted_fail INTEGER,
                    status TEXT DEFAULT 'completed'
                )
            ''')
            
            # Create departments table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS departments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    code TEXT UNIQUE NOT NULL
                )
            ''')
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            raise CustomException(e, sys)
    
    def save_prediction(self, prediction_data: Dict) -> int:
        """
        Save a prediction to the database
        
        Args:
            prediction_data: Dictionary containing prediction details
            
        Returns:
            ID of the inserted record
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO predictions (
                    user_id, gender, race_ethnicity, parental_level_of_education,
                    lunch, test_preparation_course, reading_score, writting_score,
                    predicted_math_score, risk_level, confidence_score,
                    model_version, feature_importance, shap_values
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                prediction_data.get('user_id'),
                prediction_data.get('gender'),
                prediction_data.get('race_ethnicity'),
                prediction_data.get('parental_level_of_education'),
                prediction_data.get('lunch'),
                prediction_data.get('test_preparation_course'),
                prediction_data.get('reading_score'),
                prediction_data.get('writting_score'),
                prediction_data.get('predicted_math_score'),
                prediction_data.get('risk_level'),
                prediction_data.get('confidence_score'),
                prediction_data.get('model_version', 'v1.0'),
                json.dumps(prediction_data.get('feature_importance', {})),
                json.dumps(prediction_data.get('shap_values', {}))
            ))
            
            prediction_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            # Update analytics summary
            self._update_analytics_summary()
            
            return prediction_id
            
        except Exception as e:
            raise CustomException(e, sys)
    
    def get_predictions(self, limit: int = 100, offset: int = 0, 
                       risk_level: Optional[str] = None,
                       user_id: Optional[int] = None) -> List[Dict]:
        """
        Retrieve predictions from database
        
        Args:
            limit: Maximum number of records to return
            offset: Number of records to skip
            risk_level: Filter by risk level (optional)
            user_id: Filter by user ID (optional)
            
        Returns:
            List of prediction dictionaries
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            query = 'SELECT * FROM predictions WHERE 1=1'
            params = []
            
            if risk_level:
                query += ' AND risk_level = ?'
                params.append(risk_level)
                
            if user_id is not None:
                query += ' AND user_id = ?'
                params.append(user_id)
            
            query += ' ORDER BY timestamp DESC LIMIT ? OFFSET ?'
            params.extend([limit, offset])
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            
            predictions = []
            for row in rows:
                pred = dict(row)
                # Parse JSON fields
                if pred.get('feature_importance'):
                    pred['feature_importance'] = json.loads(pred['feature_importance'])
                if pred.get('shap_values'):
                    pred['shap_values'] = json.loads(pred['shap_values'])
                predictions.append(pred)
            
            conn.close()
            return predictions
            
        except Exception as e:
            raise CustomException(e, sys)
    
    def get_prediction_by_id(self, prediction_id: int) -> Optional[Dict]:
        """Get a specific prediction by ID"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM predictions WHERE id = ?', (prediction_id,))
            row = cursor.fetchone()
            
            if row:
                pred = dict(row)
                if pred.get('feature_importance'):
                    pred['feature_importance'] = json.loads(pred['feature_importance'])
                if pred.get('shap_values'):
                    pred['shap_values'] = json.loads(pred['shap_values'])
                conn.close()
                return pred
            
            conn.close()
            return None
            
        except Exception as e:
            raise CustomException(e, sys)
    
    def get_statistics(self) -> Dict:
        """Get overall statistics"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Total predictions
            cursor.execute('SELECT COUNT(*) as total FROM predictions')
            total = cursor.fetchone()['total']
            
            # Risk distribution
            cursor.execute('''
                SELECT risk_level, COUNT(*) as count 
                FROM predictions 
                GROUP BY risk_level
            ''')
            risk_dist = {row['risk_level']: row['count'] for row in cursor.fetchall()}
            
            # Average scores
            cursor.execute('''
                SELECT 
                    AVG(predicted_math_score) as avg_math,
                    AVG(reading_score) as avg_reading,
                    AVG(writting_score) as avg_writing
                FROM predictions
            ''')
            averages = dict(cursor.fetchone())
            
            # Recent predictions (last 7 days)
            cursor.execute('''
                SELECT COUNT(*) as recent_count
                FROM predictions
                WHERE timestamp >= datetime('now', '-7 days')
            ''')
            recent_count = cursor.fetchone()['recent_count']
            
            conn.close()
            
            return {
                'total_predictions': total,
                'risk_distribution': risk_dist,
                'averages': averages,
                'recent_predictions': recent_count
            }
            
        except Exception as e:
            raise CustomException(e, sys)
    
    def _update_analytics_summary(self):
        """Update daily analytics summary"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Get today's statistics
            cursor.execute('''
                SELECT 
                    COUNT(*) as total,
                    SUM(CASE WHEN risk_level = 'High' THEN 1 ELSE 0 END) as high_risk,
                    SUM(CASE WHEN risk_level = 'Medium' THEN 1 ELSE 0 END) as medium_risk,
                    SUM(CASE WHEN risk_level = 'Low' THEN 1 ELSE 0 END) as low_risk,
                    AVG(predicted_math_score) as avg_math,
                    AVG(reading_score) as avg_reading,
                    AVG(writting_score) as avg_writing
                FROM predictions
                WHERE DATE(timestamp) = DATE('now')
            ''')
            
            stats = cursor.fetchone()
            
            # Insert or update today's summary
            cursor.execute('''
                INSERT OR REPLACE INTO analytics_summary 
                (date, total_predictions, high_risk_count, medium_risk_count, 
                 low_risk_count, avg_predicted_score, avg_reading_score, avg_writing_score)
                VALUES (DATE('now'), ?, ?, ?, ?, ?, ?, ?)
            ''', (
                stats['total'],
                stats['high_risk'],
                stats['medium_risk'],
                stats['low_risk'],
                stats['avg_math'],
                stats['avg_reading'],
                stats['avg_writing']
            ))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            raise CustomException(e, sys)
    
    def save_model_metadata(self, metadata: Dict):
        """Save model training metadata"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO model_metadata (
                    version, model_name, accuracy, precision_score,
                    recall_score, f1_score, training_samples,
                    features_used, hyperparameters
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                metadata.get('version'),
                metadata.get('model_name'),
                metadata.get('accuracy'),
                metadata.get('precision'),
                metadata.get('recall'),
                metadata.get('f1_score'),
                metadata.get('training_samples'),
                json.dumps(metadata.get('features_used', [])),
                json.dumps(metadata.get('hyperparameters', {}))
            ))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            raise CustomException(e, sys)
    
    def get_latest_model_metadata(self) -> Optional[Dict]:
        """Get the most recent model metadata"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM model_metadata 
                ORDER BY training_date DESC 
                LIMIT 1
            ''')
            
            row = cursor.fetchone()
            if row:
                metadata = dict(row)
                if metadata.get('features_used'):
                    metadata['features_used'] = json.loads(metadata['features_used'])
                if metadata.get('hyperparameters'):
                    metadata['hyperparameters'] = json.loads(metadata['hyperparameters'])
                conn.close()
                return metadata
            
            conn.close()
            return None
            
        except Exception as e:
            raise CustomException(e, sys)
    
    def save_bulk_prediction_metadata(self, batch_id: str, filename: str, 
                                      uploaded_by: str, total_students: int,
                                      predicted_pass: int, predicted_fail: int):
        """Save bulk prediction batch metadata"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO bulk_predictions (
                    batch_id, filename, uploaded_by, total_students,
                    predicted_pass, predicted_fail
                ) VALUES (?, ?, ?, ?, ?, ?)
            ''', (batch_id, filename, uploaded_by, total_students, 
                  predicted_pass, predicted_fail))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            raise CustomException(e, sys)


# Initialize database on module import
db = Database()


def test_operations():
    """Test database operations"""
    print("Testing database operations...")
    
    # Test prediction save
    test_pred = {
        'gender': 'male',
        'race_ethnicity': 'group A',
        'parental_level_of_education': "bachelor's degree",
        'lunch': 'standard',
        'test_preparation_course': 'completed',
        'reading_score': 75.0,
        'writting_score': 80.0,
        'predicted_math_score': 72.5,
        'risk_level': 'Low',
        'confidence_score': 0.85,
        'feature_importance': {'reading_score': 0.4, 'writting_score': 0.3}
    }
    
    pred_id = db.save_prediction(test_pred)
    print(f"[OK] Saved prediction with ID: {pred_id}")
    
    # Test retrieval
    predictions = db.get_predictions(limit=5)
    print(f"[OK] Retrieved {len(predictions)} predictions")
    
    # Test statistics
    stats = db.get_statistics()
    print(f"[OK] Statistics: {stats['total_predictions']} total predictions")
    
    print("All database tests passed!")


if __name__ == '__main__':
    test_operations()
