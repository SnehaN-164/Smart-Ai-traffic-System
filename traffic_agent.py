import os
import pandas as pd
from datetime import datetime
from agents.analysis_agent import TrafficAnalysisAgent
from agents.prediction_agent import TrafficPredictionAgent
from agents.signal_agent import SmartSignalControlAgent
from agents.emergency_agent import EmergencyVehiclePriorityAgent
from agents.recommendation_agent import TrafficRecommendationAgent

class SmartTrafficOrchestrator:
    """
    SmartTrafficOrchestrator coordinates the analysis, prediction, signal optimization,
    emergency override, and recommendation agents into a unified traffic control system.
    """
    def __init__(self, data_path="data/Traffic.csv", models_dir="models"):
        self.data_path = data_path
        self.models_dir = models_dir
        
        # Initialize agents
        self.analysis_agent = TrafficAnalysisAgent(data_path) if os.path.exists(data_path) else None
        self.prediction_agent = TrafficPredictionAgent(data_path, models_dir)
        self.signal_agent = SmartSignalControlAgent()
        self.emergency_agent = EmergencyVehiclePriorityAgent()
        self.recommendation_agent = TrafficRecommendationAgent()
        
    def reload_analysis_agent(self):
        """Reloads the analysis agent if the dataset has changed."""
        if os.path.exists(self.data_path):
            self.analysis_agent = TrafficAnalysisAgent(self.data_path)
            
    def process_intersection_state(self, lanes_dict, emergency_status, hour, minute, date_num, day_of_week):
        """
        Processes the state of an intersection and returns the optimized control actions.
        
        Args:
            lanes_dict (dict): Lane name -> Vehicle count. e.g. {'Lane A': 50, ...}
            emergency_status (dict): Lane name -> Emergency active dict.
            hour (int): Current hour.
            minute (int): Current minute.
            date_num (int): Day of the month.
            day_of_week (str): Day of week.
            
        Returns:
            dict: Complete control action output.
        """
        # 1. Calculate sum of vehicles currently at the intersection
        current_volume = sum(lanes_dict.values())
        
        # 2. Map vehicle counts to a categorical traffic situation
        # (Using similar thresholds as dataset labeling)
        car_c = lanes_dict.get('Lane A', 0)
        bike_c = lanes_dict.get('Lane B', 0)
        bus_c = lanes_dict.get('Lane C', 0)
        truck_c = lanes_dict.get('Lane D', 0)
        
        score = car_c * 1.0 + bike_c * 0.4 + bus_c * 3.2 + truck_c * 2.8
        if score < 40:
            current_situation = "Low"
        elif score < 100:
            current_situation = "Normal"
        elif score < 180:
            current_situation = "High"
        else:
            current_situation = "Heavy"
            
        # 3. Get predictions for the current period
        predicted_volume = None
        predicted_situation = None
        explainable_insight = ""
        situation_probs = {}
        
        try:
            pred_res = self.prediction_agent.predict_traffic(hour, minute, date_num, day_of_week)
            predicted_volume = pred_res["predicted_volume"]
            predicted_situation = pred_res["predicted_situation"]
            explainable_insight = pred_res["explainable_insight"]
            situation_probs = pred_res["situation_probabilities"]
        except Exception as e:
            explainable_insight = f"Predictions unavailable: {str(e)}"
            
        # 4. Calculate standard signal timings
        signal_res = self.signal_agent.calculate_signal_timings(lanes_dict)
        standard_timings = signal_res["timings"]
        signal_logs = signal_res["logs"]
        
        # 5. Check and apply emergency vehicle priority override
        emergency_res = self.emergency_agent.check_and_override(standard_timings, emergency_status)
        final_timings = emergency_res["timings"]
        emergency_logs = emergency_res["logs"]
        emergency_plan = emergency_res["plan"]
        override_active = emergency_res["override_active"]
        
        # 6. Generate action recommendations
        recs = self.recommendation_agent.generate_recommendations(
            current_volume=current_volume,
            current_situation=current_situation,
            predicted_volume=predicted_volume,
            predicted_situation=predicted_situation,
            hour=hour
        )
        
        # Compile logs
        all_logs = []
        all_logs.extend([f"[Signal Agent] {log}" for log in signal_logs])
        if override_active:
            all_logs.extend([f"[Emergency Agent] {log}" for log in emergency_logs])
            
        return {
            "current_volume": current_volume,
            "current_situation": current_situation,
            "predicted_volume": predicted_volume,
            "predicted_situation": predicted_situation,
            "explainable_insight": explainable_insight,
            "situation_probabilities": situation_probs,
            "final_timings": final_timings,
            "override_active": override_active,
            "emergency_plan": emergency_plan,
            "recommendations": recs,
            "reasoning_logs": all_logs
        }

if __name__ == "__main__":
    orchestrator = SmartTrafficOrchestrator()
    
    # Define test inputs
    lanes = {'Lane A': 50, 'Lane B': 20, 'Lane C': 10, 'Lane D': 60}
    emergencies = {
        'Lane A': {'ambulance': False, 'fire_truck': False, 'police': False},
        'Lane B': {'ambulance': True, 'fire_truck': False, 'police': False},
        'Lane C': {'ambulance': False, 'fire_truck': False, 'police': False},
        'Lane D': {'ambulance': False, 'fire_truck': False, 'police': False}
    }
    
    res = orchestrator.process_intersection_state(
        lanes_dict=lanes,
        emergency_status=emergencies,
        hour=17,
        minute=30,
        date_num=15,
        day_of_week="Wednesday"
    )
    
    print("Orchestration Test Results:")
    print(f"Current Situation: {res['current_situation']}")
    print(f"Predicted Situation: {res['predicted_situation']}")
    print(f"Override Active: {res['override_active']}")
    print(f"Final Timings: {res['final_timings']}")
    print("\nReasoning Logs:")
    for log in res["reasoning_logs"]:
        print(log)
