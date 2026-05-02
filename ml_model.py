

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import pickle
import os
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.preprocessing import LabelEncoder, StandardScaler, OneHotEncoder
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, precision_score, recall_score, f1_score, roc_auc_score
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import roc_curve
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from xgboost import XGBClassifier
from typing import Dict, Tuple, Any, List
import logging

logger = logging.getLogger(__name__)

class StudentMLPredictor:
    """ML-based student performance and career prediction system."""
    
    def __init__(self):
        self.models = {}
        self.preprocessor = None
        self.le_perf = None
        self.le_role = None
        self.num_cols = []
        self.cat_cols = []
        self.text_col = "area_of_interest"
        self.is_trained = False
        
    def load_or_train_models(self, dataset_path: str = None) -> bool:
        """
        Load pre-trained models or train new ones if dataset is provided.
        Returns True if models are ready for prediction.
        """
        model_path = "trained_models.pkl"
        
       
        if os.path.exists(model_path):
            try:
                with open(model_path, 'rb') as f:
                    model_data = pickle.load(f)
                    self.models = model_data['models']
                    self.preprocessor = model_data['preprocessor']
                    self.le_perf = model_data['le_perf']
                    self.le_role = model_data['le_role']
                    self.num_cols = model_data['num_cols']
                    self.cat_cols = model_data['cat_cols']
                    self.is_trained = True
                logger.info("Loaded pre-trained models successfully")
                return True
            except Exception as e:
                logger.error(f"Failed to load pre-trained models: {e}")
        
        # Train new models if dataset is provided
        if dataset_path and os.path.exists(dataset_path):
            return self._train_models(dataset_path)
        
        logger.warning("No pre-trained models found and no dataset provided for training")
        return False
    
    def _train_models(self, dataset_path: str) -> bool:
        """Train ML models using the provided dataset (anti-overfitting + optimized pipeline)."""
        try:
            # Load and preprocess data
            df = pd.read_excel(dataset_path)
            df = df.drop(["name", "degree", "attendance"], axis=1, errors='ignore')
            for col in df.columns:
                if df[col].dtype == "object":
                    df[col] = df[col].fillna(df[col].mode()[0])
                else:
                    df[col] = df[col].fillna(df[col].median())
            # Outlier handling (IQR clipping)
            num_cols = df.select_dtypes(include=["int64", "float64"]).columns
            for col in num_cols:
                Q1, Q3 = df[col].quantile([0.25, 0.75])
                IQR = Q3 - Q1
                lower, upper = Q1 - 1.5*IQR, Q3 + 1.5*IQR
                df[col] = np.clip(df[col], lower, upper)
            # Targets
            df["performance_level"] = df.apply(self._performance_level, axis=1)
            df["career_role"] = df.apply(self._career_role, axis=1)
            self.le_perf = LabelEncoder()
            df["performance_level"] = self.le_perf.fit_transform(df["performance_level"])
            self.le_role = LabelEncoder()
            df["career_role"] = self.le_role.fit_transform(df["career_role"])
            X = df.drop(["performance_level", "career_role"], axis=1)
            y_perf = df["performance_level"]
            y_role = df["career_role"]
            self.num_cols = X.select_dtypes(include=["int64", "float64"]).columns.tolist()
            self.cat_cols = [col for col in X.select_dtypes(include=["object"]).columns if col != self.text_col]
            # Preprocessor
            self.preprocessor = ColumnTransformer(
                transformers=[
                    ("num", StandardScaler(), self.num_cols),
                    ("cat", OneHotEncoder(handle_unknown="ignore"), self.cat_cols),
                    ("txt", TfidfVectorizer(max_features=150, ngram_range=(1,2), min_df=2, max_df=0.9), self.text_col),
                ]
            )
            # Splits
            X_train_p, X_test_p, y_train_p, y_test_p = train_test_split(
                X, y_perf, test_size=0.2, random_state=42, stratify=y_perf)
            X_train_r, X_test_r, y_train_r, y_test_r = train_test_split(
                X, y_role, test_size=0.2, random_state=42, stratify=y_role)
            # Models (with anti-overfitting/optimized settings)
            performance_models = {
                "Logistic Regression": LogisticRegression(max_iter=1500, C=1.0, class_weight="balanced"),
                "Random Forest": RandomForestClassifier(n_estimators=300, random_state=42, max_depth=15, min_samples_split=10, min_samples_leaf=5, class_weight="balanced"),
                "Decision Tree": DecisionTreeClassifier(max_depth=8, min_samples_split=8, min_samples_leaf=4, random_state=42),
                "SVC": SVC(kernel="rbf", C=2, probability=True, class_weight="balanced"),
                "ANN": MLPClassifier(hidden_layer_sizes=(128, 64), max_iter=500, random_state=42),
                "KNN": KNeighborsClassifier(n_neighbors=5)
            }
            career_models = {
                "Logistic Regression": LogisticRegression(
                    max_iter=800, C=0.01, solver="saga", penalty="l2",
                    class_weight="balanced", random_state=42),
                "Random Forest": RandomForestClassifier(
                    n_estimators=100, max_depth=4, min_samples_split=15, min_samples_leaf=8,
                    random_state=42, class_weight="balanced_subsample", bootstrap=True),
                "Decision Tree": DecisionTreeClassifier(
                    max_depth=6, min_samples_split=10, min_samples_leaf=5,
                    random_state=42, class_weight="balanced"),
                "SVC": SVC(
                    kernel="rbf", C=1.0, gamma=0.2, probability=True, class_weight="balanced"),
                "XGBoost": XGBClassifier(
                    n_estimators=180, learning_rate=0.03, max_depth=4, subsample=0.75,
                    colsample_bytree=0.7, reg_lambda=5, reg_alpha=2, gamma=0.2,
                    min_child_weight=3, random_state=42, use_label_encoder=False, eval_metric='mlogloss'),
                "ANN": MLPClassifier(
                    hidden_layer_sizes=(64, 32), activation='relu', solver='adam', alpha=0.02,
                    learning_rate_init=0.002, max_iter=500, early_stopping=True,
                    validation_fraction=0.2, random_state=42),
                "KNN": KNeighborsClassifier(n_neighbors=5)
            }
            # Train and evaluate performance models
            perf_scores = {}
            for name, model in performance_models.items():
                pipe = Pipeline([("preprocessor", self.preprocessor), ("model", model)])
                pipe.fit(X_train_p, y_train_p)
                preds = pipe.predict(X_test_p)
                acc = accuracy_score(y_test_p, preds)
                perf_scores[name] = (acc, pipe)
            best_perf_model_name = max(perf_scores, key=lambda k: perf_scores[k][0])
            best_perf_model = perf_scores[best_perf_model_name][1]
            # Train and evaluate career models
            role_scores = {}
            for name, model in career_models.items():
                pipe = Pipeline([("preprocessor", self.preprocessor), ("model", model)])
                pipe.fit(X_train_r, y_train_r)
                preds = pipe.predict(X_test_r)
                acc = accuracy_score(y_test_r, preds)
                role_scores[name] = (acc, pipe)
            best_role_model_name = max(role_scores, key=lambda k: role_scores[k][0])
            best_role_model = role_scores[best_role_model_name][1]
            # Save only the best models
            self.models = {
                "performance": best_perf_model.named_steps["model"],
                "career": best_role_model.named_steps["model"]
            }
            # Save all required objects for prediction
            model_data = {
                'models': self.models,
                'preprocessor': self.preprocessor,
                'le_perf': self.le_perf,
                'le_role': self.le_role,
                'num_cols': self.num_cols,
                'cat_cols': self.cat_cols
            }
            with open("trained_models.pkl", "wb") as f:
                pickle.dump(model_data, f)
            self.is_trained = True
            logger.info(f"Models trained and saved. Best Performance: {best_perf_model_name}, Best Career: {best_role_model_name}")
            return True
        except Exception as e:
            logger.error(f"Failed to train models: {e}")
            return False
    
    def _performance_level(self, row) -> str:
        """Calculate performance level based on user-provided logic."""
        if row['cgpa'] > 8.0 and row['arrears'] == 0 and 1 <= row['projects'] <= 3 and \
           1 <= row['hackathons'] <= 3 and 1 <= row['awards'] <= 3 and row['internships'] in [1,2,3]:
            return "High"
        elif 6.5 <= row['cgpa'] <= 7.9 and row['arrears'] <= 2 and \
             row['projects'] <= 1 and row['hackathons'] <= 1 and row['awards'] <= 1 and row['internships'] <= 1:
            return "Medium"
        else:
            return "Low"
    
    def _career_role(self, row) -> str:
        """Predict career role based on certifications and area of interest."""
        aoi = str(row["area_of_interest"]).lower()
        if row["python_certifications"] > 0 or "python" in aoi:
            return "Software Developer"
        elif row["Data analytics_certifications"] > 0 or "data" in aoi:
            return "Data Scientist"
        elif row["ML_certifications"] > 0 or "ai" in aoi or "ml" in aoi:
            return "ML Engineer"
        elif row["Cloud_certifications"] > 0 or "cloud" in aoi:
            return "Cloud Engineer"
        elif row["Cybersecurity_certifications"] > 0 or "security" in aoi:
            return "Cybersecurity Specialist"
        elif row["Software Testing_certifications"] > 0 or "testing" in aoi:
            return "Software Tester"
        elif row["web development_certifications"] > 0 or "web" in aoi:
            return "Web Developer"
        else:
            return "Other"
    
    def predict(self, student_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Make predictions for student performance and career role.
        
        Args:
            student_data: Dictionary containing student information
            
        Returns:
            Dictionary with predictions and confidence scores
        """
        if not self.is_trained:
            return {"error": "Models not trained or loaded"}
        
        try:
            # Convert student data to DataFrame
            df = pd.DataFrame([student_data])
            
            # Ensure all required columns are present
            required_cols = self.num_cols + self.cat_cols + [self.text_col]
            for col in required_cols:
                if col not in df.columns:
                    if col in self.num_cols:
                        df[col] = 0  # Default numeric value
                    else:
                        df[col] = ""  # Default categorical/text value
            
            # Make predictions
            perf_pipe = Pipeline([("preprocessor", self.preprocessor), ("model", self.models["performance"])])
            career_pipe = Pipeline([("preprocessor", self.preprocessor), ("model", self.models["career"])])
            
            perf_pred_encoded = perf_pipe.predict(df)[0]
            career_pred_encoded = career_pipe.predict(df)[0]
            
            # Get prediction probabilities
            perf_prob = perf_pipe.predict_proba(df)[0]
            career_prob = career_pipe.predict_proba(df)[0]
            
            # Decode predictions
            perf_level = self.le_perf.inverse_transform([perf_pred_encoded])[0]
            career_role = self.le_role.inverse_transform([career_pred_encoded])[0]
            
            # Get confidence scores
            perf_confidence = float(max(perf_prob))
            career_confidence = float(max(career_prob))
            
            return {
                "performance_level": perf_level,
                "performance_confidence": perf_confidence,
                "career_role": career_role,
                "career_confidence": career_confidence,
                "success": True
            }
            
        except Exception as e:
            logger.error(f"Prediction failed: {e}")
            return {"error": str(e), "success": False}

# Global instance
ml_predictor = StudentMLPredictor()
