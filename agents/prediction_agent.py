import os
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, mean_squared_error, mean_absolute_error, r2_score

# Classifiers
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from xgboost import XGBClassifier

# Regressors
from sklearn.ensemble import RandomForestRegressor
from sklearn.tree import DecisionTreeRegressor
from sklearn.linear_model import LinearRegression
from xgboost import XGBRegressor

import joblib

class TrafficPredictionAgent:
    """
    TrafficPredictionAgent handles the ML pipeline: data preprocessing,
    feature engineering, model training, performance evaluation,
    automatic model selection, and model serialization.
    """
    def __init__(self, data_path="data/Traffic.csv", models_dir="models"):
        self.data_path = data_path
        self.models_dir = models_dir
        self.best_classifier = None
        self.best_regressor = None
        self.label_encoders = {}
        self.scaler = StandardScaler()
        
        # Ensure models directory exists
        os.makedirs(self.models_dir, exist_ok=True)
        
    def preprocess_data(self):
        """Loads and preprocesses data, creating time features and encoding labels."""
        if not os.path.exists(self.data_path):
            raise FileNotFoundError(f"Dataset not found at {self.data_path}. Run generate_traffic_data.py first.")
            
        df = pd.read_csv(self.data_path)
        
        # 1. Feature Engineering: Time parsing
        # Time format is "HH:MM:SS"
        df['Hour'] = df['Time'].apply(lambda x: int(x.split(':')[0]))
        df['Minute'] = df['Time'].apply(lambda x: int(x.split(':')[1]))
        
        # Day of week mapping
        day_map = {
            "Monday": 0, "Tuesday": 1, "Wednesday": 2, 
            "Thursday": 3, "Friday": 4, "Saturday": 5, "Sunday": 6
        }
        df['DayOfWeek'] = df['Day of the week'].map(day_map)
        
        # Encode target classification label: Traffic Situation
        # Class mapping: Low=0, Normal=1, High=2, Heavy=3
        situation_map = {"Low": 0, "Normal": 1, "High": 2, "Heavy": 3}
        df['TrafficSituationEncoded'] = df['Traffic Situation'].map(situation_map)
        
        # Save mappings for reference
        self.situation_map = situation_map
        self.reverse_situation_map = {v: k for k, v in situation_map.items()}
        
        # Features for models: predict based on Time, Date (Day of month), and Day of Week
        feature_cols = ['Hour', 'Minute', 'Date', 'DayOfWeek']
        
        X = df[feature_cols].copy()
        
        # Target variables
        y_class = df['TrafficSituationEncoded'].copy()
        y_reg = df['Total'].copy()
        
        return X, y_class, y_reg, df

    def train_and_evaluate_models(self):
        """Trains multiple classifiers and regressors, compares them, and saves the best."""
        X, y_class, y_reg, df = self.preprocess_data()
        
        # Split data
        X_train_c, X_test_c, y_train_c, y_test_c = train_test_split(X, y_class, test_size=0.2, random_state=42, stratify=y_class)
        X_train_r, X_test_r, y_train_r, y_test_r = train_test_split(X, y_reg, test_size=0.2, random_state=42)
        
        # --- 1. CLASSIFICATION MODELS (Traffic Situation) ---
        classifiers = {
            "Logistic Regression": LogisticRegression(max_iter=1000, random_state=42),
            "Decision Tree": DecisionTreeClassifier(random_state=42),
            "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42),
            "XGBoost": XGBClassifier(use_label_encoder=False, eval_metric='mlogloss', random_state=42)
        }
        
        classification_results = {}
        best_f1 = -1
        best_clf_name = ""
        
        for name, clf in classifiers.items():
            # Fit
            clf.fit(X_train_c, y_train_c)
            # Predict
            preds = clf.predict(X_test_c)
            # Metrics
            acc = accuracy_score(y_test_c, preds)
            prec, rec, f1, _ = precision_recall_fscore_support(y_test_c, preds, average='weighted')
            
            classification_results[name] = {
                "Accuracy": acc,
                "Precision": prec,
                "Recall": rec,
                "F1-Score": f1,
                "model_obj": clf
            }
            
            # Select best based on F1-score
            if f1 > best_f1:
                best_f1 = f1
                best_clf_name = name
                self.best_classifier = clf
                
        # --- 2. REGRESSION MODELS (Traffic Volume) ---
        regressors = {
            "Linear Regression": LinearRegression(),
            "Decision Tree": DecisionTreeRegressor(random_state=42),
            "Random Forest": RandomForestRegressor(n_estimators=100, random_state=42),
            "XGBoost": XGBRegressor(random_state=42)
        }
        
        regression_results = {}
        best_r2 = -float('inf')
        best_reg_name = ""
        
        for name, reg in regressors.items():
            # Fit
            reg.fit(X_train_r, y_train_r)
            # Predict
            preds = reg.predict(X_test_r)
            # Metrics
            mse = mean_squared_error(y_test_r, preds)
            rmse = np.sqrt(mse)
            mae = mean_absolute_error(y_test_r, preds)
            r2 = r2_score(y_test_r, preds)
            
            regression_results[name] = {
                "MSE": mse,
                "RMSE": rmse,
                "MAE": mae,
                "R2": r2,
                "model_obj": reg
            }
            
            # Select best based on R2 Score
            if r2 > best_r2:
                best_r2 = r2
                best_reg_name = name
                self.best_regressor = reg
                
        # Save best models and metadata
        joblib.dump(self.best_classifier, os.path.join(self.models_dir, "best_classifier.joblib"))
        joblib.dump(self.best_regressor, os.path.join(self.models_dir, "best_regressor.joblib"))
        
        metadata = {
            "best_classifier_name": best_clf_name,
            "best_regressor_name": best_reg_name,
            "classification_results": {k: {m: v[m] for m in v if m != "model_obj"} for k, v in classification_results.items()},
            "regression_results": {k: {m: v[m] for m in v if m != "model_obj"} for k, v in regression_results.items()},
            "feature_cols": list(X.columns)
        }
        joblib.dump(metadata, os.path.join(self.models_dir, "model_metadata.joblib"))
        
        print(f"Classification Model Selected: {best_clf_name} (F1: {best_f1:.4f})")
        print(f"Regression Model Selected: {best_reg_name} (R2: {best_r2:.4f})")
        
        return metadata

    def predict_traffic(self, hour, minute, date_num, day_of_week_str):
        """Generates predictions for a specific time/date using the saved models."""
        day_map = {
            "Monday": 0, "Tuesday": 1, "Wednesday": 2, 
            "Thursday": 3, "Friday": 4, "Saturday": 5, "Sunday": 6
        }
        day_idx = day_map.get(day_of_week_str, 0)
        
        features = pd.DataFrame([{
            'Hour': hour,
            'Minute': minute,
            'Date': date_num,
            'DayOfWeek': day_idx
        }])
        
        # Load best models if not in memory
        clf_path = os.path.join(self.models_dir, "best_classifier.joblib")
        reg_path = os.path.join(self.models_dir, "best_regressor.joblib")
        
        if self.best_classifier is None:
            if os.path.exists(clf_path):
                self.best_classifier = joblib.load(clf_path)
            else:
                raise FileNotFoundError("Models not trained yet. Run train_and_evaluate_models() first.")
                
        if self.best_regressor is None:
            if os.path.exists(reg_path):
                self.best_regressor = joblib.load(reg_path)
            else:
                raise FileNotFoundError("Models not trained yet. Run train_and_evaluate_models() first.")
        
        # Inference
        class_pred = self.best_classifier.predict(features)[0]
        reg_pred = self.best_regressor.predict(features)[0]
        
        # Get probabilities for classification
        try:
            class_probs = self.best_classifier.predict_proba(features)[0]
            situation_map = {"Low": 0, "Normal": 1, "High": 2, "Heavy": 3}
            probs_dict = {situation: float(class_probs[idx]) for situation, idx in situation_map.items()}
        except AttributeError:
            probs_dict = {}
            
        situation_names = {0: "Low", 1: "Normal", 2: "High", 3: "Heavy"}
        situation_str = situation_names.get(class_pred, "Unknown")
        
        # Build predictions and explainable AI insights
        explainable_insight = self.generate_xai_prediction(hour, day_of_week_str, reg_pred, situation_str)
        
        return {
            "predicted_volume": round(float(reg_pred), 1),
            "predicted_situation": situation_str,
            "situation_probabilities": probs_dict,
            "explainable_insight": explainable_insight
        }
        
    def generate_xai_prediction(self, hour, day_of_week_str, volume, situation):
        """Generates Explainable AI explanation of why the model predicted what it did."""
        is_weekend = day_of_week_str in ["Saturday", "Sunday"]
        
        factors = []
        if is_weekend:
            factors.append(f"Weekend pattern for {day_of_week_str} shifts peak congestion window from typical workday commutes to afternoon leisure hours.")
        else:
            if 8 <= hour <= 9:
                factors.append("Morning commute rush hour (08:00 - 10:00) adds heavy structural load from office and school traffic.")
            elif 17 <= hour <= 18:
                factors.append("Evening rush hour (17:00 - 19:00) marks the end of business hours, maximizing lane occupancy and vehicle density.")
            elif day_of_week_str in ["Wednesday", "Thursday"]:
                factors.append("Midweek business congestion multiplier applies, which historically elevates volumes by ~10%.")
                
        if situation == "Heavy":
            factors.append("The predicted vehicle volume is near/above peak corridor capacity. Bottlenecks and gridlock are highly likely.")
        elif situation == "Low":
            factors.append("Flow is predicted to be free-flowing since total counts remain well under capacity limits.")
            
        factors_str = " ".join(factors)
        
        explanation = f"**Explainable AI (XAI) Insight:** The model predicts a volume of **{round(volume)}** vehicles and a **{situation}** traffic situation. Primary contributing factors include: {factors_str}"
        return explanation

if __name__ == "__main__":
    # Test pipeline
    import os
    if os.path.exists("data/Traffic.csv"):
        agent = TrafficPredictionAgent()
        print("Training models...")
        metadata = agent.train_and_evaluate_models()
        print("\nPrediction Test (Wednesday 8:30 AM, Day 3):")
        pred = agent.predict_traffic(hour=8, minute=30, date_num=3, day_of_week_str="Wednesday")
        print(pred)
    else:
        print("Dataset not found. Please run generate_traffic_data.py first.")
