import argparse
import sys
import os
from agents.prediction_agent import TrafficPredictionAgent

def main():
    parser = argparse.ArgumentParser(description="Generate Traffic Congestion & Volume Predictions")
    parser.add_argument("--hour", type=int, help="Hour of the day (0-23)")
    parser.add_argument("--minute", type=int, help="Minute of the hour (0-59, usually 15-min intervals)")
    parser.add_argument("--date", type=int, help="Day of the month (1-31)")
    parser.add_argument("--day", type=str, help="Day of the week (e.g. Wednesday)")
    
    args = parser.parse_args()
    
    # Check if models exist
    clf_path = "models/best_classifier.joblib"
    reg_path = "models/best_regressor.joblib"
    
    if not (os.path.exists(clf_path) and os.path.exists(reg_path)):
        print("[-] Error: Serialized models not found in 'models/' directory.")
        print("[*] Please train the models first by running: py train_model.py")
        sys.exit(1)
        
    # If no CLI args are provided, prompt user interactively
    if args.hour is None or args.minute is None or args.date is None or args.day is None:
        print("====================================================")
        print("  SMART TRAFFIC MANAGEMENT AI AGENT - PREDICTION CLI")
        print("====================================================")
        print("[*] No arguments provided. Entering interactive mode.\n")
        
        try:
            hour = int(input("Enter Hour (0-23): "))
            minute = int(input("Enter Minute (0-59): "))
            date = int(input("Enter Day of Month (1-31): "))
            day = input("Enter Day of Week (e.g., Monday): ").strip().capitalize()
        except ValueError:
            print("[-] Invalid input. Please enter numbers for hour, minute, and date.")
            sys.exit(1)
    else:
        hour = args.hour
        minute = args.minute
        date = args.date
        day = args.day.strip().capitalize()
        
    days_list = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    if day not in days_list:
        print(f"[-] Invalid day: '{day}'. Must be one of: {', '.join(days_list)}")
        sys.exit(1)
        
    if not (0 <= hour <= 23) or not (0 <= minute <= 59) or not (1 <= date <= 31):
        print("[-] Invalid inputs. Please ensure: Hour [0-23], Minute [0-59], Date [1-31].")
        sys.exit(1)
        
    # Perform prediction
    print("\n[*] Initializing prediction pipeline and running inference...")
    try:
        agent = TrafficPredictionAgent()
        res = agent.predict_traffic(hour, minute, date, day)
        
        print("\n================ PREDICTION RESULTS ================")
        print(f"Input Period:        {day}, Day {date} @ {hour:02d}:{minute:02d}")
        print(f"Predicted Volume:    {res['predicted_volume']} vehicles")
        print(f"Traffic Situation:   {res['predicted_situation']}")
        
        if res['situation_probabilities']:
            print("\nProbability Distribution:")
            for sit, prob in res['situation_probabilities'].items():
                bar = "#" * int(prob * 20) + "-" * (20 - int(prob * 20))
                print(f"  {sit:10}: {bar} {prob*100:.1f}%")
                
        print("----------------------------------------------------")
        print(res['explainable_insight'])
        print("====================================================")
        
    except Exception as e:
        print(f"[-] Prediction failed: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
