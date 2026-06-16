import os
import sys
from agents.prediction_agent import TrafficPredictionAgent

def main():
    print("====================================================")
    print("   SMART TRAFFIC MANAGEMENT AI AGENT - TRAINING")
    print("====================================================")
    
    data_path = "data/Traffic.csv"
    models_dir = "models"
    
    # Verify dataset exists
    if not os.path.exists(data_path):
        print(f"[-] Error: Dataset not found at {data_path}.")
        print("[*] Running dataset generator to create synthetic traffic data...")
        from data.generate_traffic_data import generate_traffic_dataset
        generate_traffic_dataset(data_path, num_days=30)
        
    print("[*] Initializing Traffic Prediction Agent...")
    agent = TrafficPredictionAgent(data_path=data_path, models_dir=models_dir)
    
    print("[*] Loading data, engineering features, and training models...")
    try:
        metadata = agent.train_and_evaluate_models()
        
        print("\n[+] Model Training Complete!")
        print("----------------------------------------------------")
        print(f"Selected Classification Model: {metadata['best_classifier_name']}")
        print("Metrics Comparison (F1-Score):")
        for model_name, metrics in metadata['classification_results'].items():
            print(f"  - {model_name:20}: F1 = {metrics['F1-Score']:.4f} (Acc: {metrics['Accuracy']:.4f})")
            
        print("----------------------------------------------------")
        print(f"Selected Regression Model: {metadata['best_regressor_name']}")
        print("Metrics Comparison (R2 Score):")
        for model_name, metrics in metadata['regression_results'].items():
            print(f"  - {model_name:20}: R2 = {metrics['R2']:.4f} (RMSE: {metrics['RMSE']:.2f})")
        print("====================================================")
        print("[*] Saved best models and training metadata to 'models/' folder.")
        
    except Exception as e:
        print(f"[-] Training pipeline failed with error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
