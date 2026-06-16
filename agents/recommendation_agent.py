class TrafficRecommendationAgent:
    """
    TrafficRecommendationAgent analyzes predictions and historical metrics to generate
    actionable advisories, warnings, rerouting plans, and signal control updates.
    """
    def __init__(self):
        pass
        
    def generate_recommendations(self, current_volume, current_situation, predicted_volume=None, predicted_situation=None, hour=None):
        """
        Generates traffic control recommendations.
        
        Args:
            current_volume (int): Current vehicle count.
            current_situation (str): Current traffic situation (Low, Normal, High, Heavy).
            predicted_volume (float, optional): Forecasted vehicle volume.
            predicted_situation (str, optional): Forecasted traffic situation.
            hour (int, optional): Current hour of day.
            
        Returns:
            list: List of dictionaries containing recommendation details (type, impact, description).
        """
        recommendations = []
        
        # 1. Congestion Warnings & Alerts
        if current_situation in ["Heavy", "High"]:
            recommendations.append({
                "type": "⚠️ Traffic Alert",
                "priority": "HIGH",
                "category": "Congestion Warning",
                "description": f"Real-time volume is high ({current_volume} vehicles) causing a '{current_situation}' congestion status.",
                "action": "Trigger dynamic roadside messaging to warn incoming drivers of delays and advise speed reduction to 40 km/h."
            })
        
        # 2. Peak Hour warnings
        if hour is not None:
            if 8 <= hour <= 9 or 17 <= hour <= 18:
                recommendations.append({
                    "type": "⏱️ Peak Hour Alert",
                    "priority": "MEDIUM",
                    "category": "Commuter Advisory",
                    "description": f"Currently in active rush hour peak (Hour: {hour:02d}:00). Expect increased lane occupancy across all arterials.",
                    "action": "Advise freight vehicles to hold in staging areas or use secondary bypass routes until off-peak hours."
                })
                
        # 3. Alternative routes / Rerouting recommendations
        if current_situation == "Heavy" or (predicted_situation == "Heavy"):
            recommendations.append({
                "type": "🛣️ Rerouting Advisory",
                "priority": "HIGH",
                "category": "Traffic Flow Control",
                "description": "Corridor congestion has reached critical thresholds, indicating impending gridlock.",
                "action": "Reroute incoming traffic from the main highway at Junction 4 to the North Bypass Road. Anticipated travel time savings: 12 minutes."
            })
            
        # 4. Signal Optimization Suggestions
        if current_situation in ["High", "Heavy"] or predicted_situation in ["High", "Heavy"]:
            recommendations.append({
                "type": "🚦 Signal Optimization",
                "priority": "MEDIUM",
                "category": "Junction Control",
                "description": "Inflow rates are exceeding typical clearing cycle efficiency.",
                "action": "Extend cycle length from 120s to 150s, adding 15 seconds of green phase to the primary congestion axis."
            })
        elif current_situation == "Low":
            recommendations.append({
                "type": "🟢 Free Flow Mode",
                "priority": "LOW",
                "category": "Energy Optimization",
                "description": "Traffic volume is minimal. Standard fixed signal cycles are inefficient.",
                "action": "Activate vehicle-actuated mode (sensors check presence) or switch signals to yellow flashing warning beacons for low-density night operations."
            })
            
        # 5. Predictive Warnings
        if predicted_situation in ["High", "Heavy"] and current_situation not in ["High", "Heavy"]:
            recommendations.append({
                "type": "🔮 Predictive Warning",
                "priority": "MEDIUM",
                "category": "Proactive Management",
                "description": f"Predictive model forecasts traffic situation rising to '{predicted_situation}' within the next hour (expected volume: {round(predicted_volume)}).",
                "action": "Proactively increase green phases on primary lanes by 10% before queue accumulation begins."
            })
            
        # Default recommendation if empty
        if not recommendations:
            recommendations.append({
                "type": "✅ System Normal",
                "priority": "LOW",
                "category": "Operational Status",
                "description": "Traffic flow is normal and balanced across all lanes.",
                "action": "Maintain standard automated signal control patterns. Continuous monitoring active."
            })
            
        return recommendations

if __name__ == "__main__":
    agent = TrafficRecommendationAgent()
    recs = agent.generate_recommendations(current_volume=160, current_situation="Heavy", predicted_volume=180, predicted_situation="Heavy", hour=17)
    for rec in recs:
        print(f"{rec['type']} [{rec['priority']}]: {rec['description']}")
        print(f"Action: {rec['action']}\n")
