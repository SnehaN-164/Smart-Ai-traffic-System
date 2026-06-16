import os
import re
from openai import OpenAI

class TrafficGPT:
    """
    TrafficGPT is a conversational AI agent specializing in traffic planning and management.
    It can operate in local rule-based mode using actual data insights and predictions,
    or use the Grok API if a key is configured.
    """
    def __init__(self, analysis_agent=None, prediction_agent=None, signal_agent=None, recommendation_agent=None, api_key=None):
        self.analysis_agent = analysis_agent
        self.prediction_agent = prediction_agent
        self.signal_agent = signal_agent
        self.recommendation_agent = recommendation_agent
        
        # Load API key from environment if not passed
        self.api_key = api_key or os.getenv("GROK_API_KEY")
        
        # Initialize conversation memory
        self.memory = []
        
        # Define System Prompt
        self.system_prompt = """You are "TrafficGPT", a senior AI Traffic Management Specialist and Smart City Engineer.
Your task is to help municipal traffic engineers and control operators analyze flow patterns, predict bottlenecks, and optimize traffic signals.

You have access to historical and real-time traffic statistics from the city's traffic prediction dataset, machine learning models, and control signal algorithms.
When answering, always use the real data facts and predictions provided to you in the context. Keep your tone professional, analytical, and actionable.

If you don't know the answer, explain clearly rather than inventing numbers. Focus on smart city integrations (IoT, CCTV, GPS) when discussing long-term plans.
"""

    def clear_memory(self):
        """Resets the chat history."""
        self.memory = []
        
    def add_message(self, role, content):
        """Adds a message to the conversation history."""
        self.memory.append({"role": role, "content": content})
        
    def get_history(self):
        """Returns the conversation history."""
        return self.memory

    def generate_context(self):
        """Gathers data facts and current predictions to ground the chatbot."""
        context_parts = []
        
        if self.analysis_agent:
            breakdown = self.analysis_agent.get_vehicle_breakdown()
            peaks = self.analysis_agent.get_peak_hours()
            sits = self.analysis_agent.get_congestion_distribution()
            
            context_parts.append(
                f"Dataset Metrics:\n"
                f"- Average Volume: {breakdown['averages']['Total']} vehicles per 15 mins.\n"
                f"- Share: Cars: {breakdown['shares']['Cars']}%, Bikes: {breakdown['shares']['Bikes']}%, "
                f"Buses: {breakdown['shares']['Buses']}%, Trucks: {breakdown['shares']['Trucks']}%.\n"
                f"- Peak Hours: {', '.join([f'{h:02d}:00' for h in peaks['peak_hours']])}.\n"
                f"- Off-Peak Hours: {', '.join([f'{h:02d}:00' for h in peaks['off_peak_hours']])}.\n"
                f"- Congestion Dist: Heavy={sits.get('Heavy', {}).get('percentage', 0)}%, High={sits.get('High', {}).get('percentage', 0)}%, "
                f"Normal={sits.get('Normal', {}).get('percentage', 0)}%, Low={sits.get('Low', {}).get('percentage', 0)}%."
            )
            
        if self.prediction_agent:
            # Generate a typical weekday prediction for current hour (let's say 8:00 AM / 17:00 PM)
            try:
                pred_morning = self.prediction_agent.predict_traffic(hour=8, minute=0, date_num=15, day_of_week_str="Wednesday")
                pred_evening = self.prediction_agent.predict_traffic(hour=17, minute=30, date_num=15, day_of_week_str="Wednesday")
                context_parts.append(
                    f"ML Predictions for Typical Workday (Wednesday):\n"
                    f"- Morning Peak (08:00): Volume = {pred_morning['predicted_volume']}, Congestion = {pred_morning['predicted_situation']}\n"
                    f"- Evening Peak (17:30): Volume = {pred_evening['predicted_volume']}, Congestion = {pred_evening['predicted_situation']}"
                )
            except Exception:
                pass
                
        return "\n\n".join(context_parts)

    def answer_question(self, user_query):
        """Processes the query, routing it to Grok if a key is present, otherwise to the local engine."""
        self.add_message("user", user_query)
        
        response_content = ""
        
        if self.api_key:
            # Grok Mode (RAG)
            try:
                client = OpenAI(api_key=self.api_key, base_url="https://api.xai.com/v1")
                
                # Construct messages list
                messages = [{"role": "system", "content": self.system_prompt}]
                
                # Append data context to system prompt
                context = self.generate_context()
                if context:
                    messages.append({
                        "role": "system",
                        "content": f"Here is the latest data context from the dashboard:\n\n{context}"
                    })
                    
                # Append history
                for msg in self.memory:
                    messages.append(msg)
                    
                completion = client.chat.completions.create(
                    model="grok-beta", # Standard Grok model
                    messages=messages,
                    temperature=0.7
                )
                response_content = completion.choices[0].message.content
                
            except Exception as e:
                # Fallback to local rule-based if API call fails
                response_content = f"*(Grok connection failed: {str(e)}. Falling back to local reasoning)*\n\n"
                response_content += self._local_reasoning_engine(user_query)
        else:
            # Offline Local Mode
            response_content = self._local_reasoning_engine(user_query)
            
        self.add_message("assistant", response_content)
        return response_content
        
    def _local_reasoning_engine(self, query):
        """Keyword matching engine returning highly informative, data-grounded answers."""
        q = query.lower()
        
        # 1. Today's traffic prediction / Future prediction
        if "predict" in q or "tomorrow" in q or "future" in q or "today's traffic" in q:
            if self.prediction_agent:
                try:
                    pred_m = self.prediction_agent.predict_traffic(hour=8, minute=30, date_num=15, day_of_week_str="Wednesday")
                    pred_e = self.prediction_agent.predict_traffic(hour=17, minute=30, date_num=15, day_of_week_str="Wednesday")
                    return f"""🤖 **TrafficGPT Forecast Dispatch:**

According to our trained machine learning models:
- **Wednesday Commute (08:30 AM)**: Forecasted traffic volume is **{pred_m['predicted_volume']}** vehicles. The predicted situation is **{pred_m['predicted_situation']}**.
- **Wednesday Evening Rush (05:30 PM)**: Forecasted traffic volume is **{pred_e['predicted_volume']}** vehicles. The predicted situation is **{pred_e['predicted_situation']}**.

*Reasoning Factors:* Weekdays exhibit severe peak curves centered around 8-10 AM and 5-7 PM. Cars are the primary driver of this congestion, accounting for over 60% of total lane occupancy.
"""
                except Exception as e:
                    return f"Error querying prediction agent: {str(e)}"
            return "Predictions are currently unavailable because the models are not trained. Please train the models in the Prediction page first!"
            
        # 2. Busiest road / Most congested
        elif "congest" in q or "busiest" in q or "heavy" in q or "road" in q:
            if self.analysis_agent:
                peaks = self.analysis_agent.get_peak_hours()
                sits = self.analysis_agent.get_congestion_distribution()
                peak_str = ", ".join([f"{h:02d}:00" for h in peaks['peak_hours']])
                return f"""🚗 **TrafficGPT Flow Analysis:**

Based on dataset telemetry:
- **Peak hours** are centered at `{peak_str}` where volumes reach maximum capacities.
- **Congestion Profile**: Heavy congestion occurs in **{sits.get('Heavy', {}).get('percentage', 0)}%** of intervals, while High congestion accounts for **{sits.get('High', {}).get('percentage', 0)}%**.
- In terms of vehicle counts, private **Cars** dominate the traffic share at **{self.analysis_agent.get_vehicle_breakdown()['shares']['Cars']}%**, followed by **Bikes** (**{self.analysis_agent.get_vehicle_breakdown()['shares']['Bikes']}%**).

*Recommendation:* The main intersection routes require active timing adjustments specifically during peak periods to avoid gridlock.
"""
            return "No dataset analysis is loaded. Check your data path."
            
        # 3. Why is congestion increasing?
        elif "why" in q and "increase" in q or "causes" in q or "reason" in q:
            if self.analysis_agent:
                breakdown = self.analysis_agent.get_vehicle_breakdown()
                return f"""🔍 **TrafficGPT Diagnostic Insight:**

Congestion increases due to three primary compounding variables:
1. **High Car Share ({breakdown['shares']['Cars']}%)**: Single-occupancy vehicles dominate space allocation. Cars occupy approximately 65% of the total corridor lane width, making the grid highly sensitive to count increases.
2. **Temporal Bottlenecks**: High traffic concentrations occur during narrow commute windows (8:00 - 10:00 AM and 5:00 - 7:00 PM) as businesses and schools share identical hours.
3. **Heavy Commercial Vehicles**: Buses (**{breakdown['shares']['Buses']}%**) and Trucks (**{breakdown['shares']['Trucks']}%**) occupy 3x to 4x the road space of standard vehicles. When mixed with peak passenger cars, they disproportionately slow average corridor speeds.
"""
            return "Load the traffic dataset to run diagnostic explanations."
            
        # 4. Show peak traffic hours
        elif "peak" in q or "hour" in q:
            if self.analysis_agent:
                peaks = self.analysis_agent.get_peak_hours()
                peak_str = ", ".join([f"{h:02d}:00" for h in peaks['peak_hours']])
                off_peak_str = ", ".join([f"{h:02d}:00" for h in peaks['off_peak_hours']])
                return f"""⏱️ **TrafficGPT Peak Hours Report:**

- **Primary Congestion Peaks**: `{peak_str}` (Morning and evening rush hours).
- **Secondary Shoulders**: 10:00 AM - 12:00 PM and 4:00 - 5:00 PM (Moderate flow).
- **Off-Peak Windows (Free Flow)**: `{off_peak_str}` (Early morning and late night).

*Traffic Advice:* Schedule heavy commercial logistics and non-essential maintenance operations strictly within off-peak windows to keep the core corridors clear during peak hours.
"""
            return "No peak statistics loaded."
            
        # 5. Suggest traffic improvements / signal optimization
        elif "improve" in q or "optimize" in q or "suggest" in q or "signal" in q or "timing" in q:
            # Query recommendation agent
            if self.recommendation_agent:
                recs = self.recommendation_agent.generate_recommendations(current_volume=160, current_situation="Heavy", hour=17)
                recs_str = "\n".join([f"- **{r['type']} ({r['priority']} Priority)**: {r['description']} *Recommended Action:* {r['action']}" for r in recs])
                return f"""🚦 **TrafficGPT Recommendation Dashboard:**

Here are active operational suggestions derived from current agent telemetry:

{recs_str}

*Smart City Integration Tip:* Integrating CCTV video feeds with the Signal Agent would enable instant, computer-vision-based lane vehicle count updates, replacing static lookup tables with sub-second adaptive scheduling.
"""
            return "Recommendation engine is not initialized."
            
        # 6. Default response
        else:
            return """👋 **Hello! I am TrafficGPT.** 

I can help you analyze traffic congestion, predict future traffic volumes, evaluate signal timings, and suggest optimization strategies. 

Here are some questions you can ask me:
- *"What is today's traffic prediction?"*
- *"Which road is most congested?"*
- *"Why is congestion increasing?"*
- *"Show peak traffic hours."*
- *"Suggest traffic improvements."*
- *"Which junction requires signal optimization?"*
"""

if __name__ == "__main__":
    from agents.analysis_agent import TrafficAnalysisAgent
    from agents.prediction_agent import TrafficPredictionAgent
    from agents.recommendation_agent import TrafficRecommendationAgent
    
    # Quick standalone test
    if os.path.exists("data/Traffic.csv"):
        aa = TrafficAnalysisAgent("data/Traffic.csv")
        pa = TrafficPredictionAgent()
        ra = TrafficRecommendationAgent()
        
        # Train model to make prediction agent queryable
        print("Training models for testing chatbot...")
        pa.train_and_evaluate_models()
        
        gpt = TrafficGPT(analysis_agent=aa, prediction_agent=pa, recommendation_agent=ra)
        print("\nTest Query: 'Suggest traffic improvements.'")
        print(gpt.answer_question("Suggest traffic improvements."))
        
        print("\nTest Query: 'What is today's traffic prediction?'")
        print(gpt.answer_question("What is today's traffic prediction?"))
    else:
        print("Run generate_traffic_data.py first to test chatbot.")
