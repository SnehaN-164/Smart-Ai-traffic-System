import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def generate_traffic_dataset(output_path, num_days=30):
    print(f"Generating synthetic traffic dataset for {num_days} days...")
    
    # Set random seed for reproducibility
    np.random.seed(42)
    
    # Define start date
    start_date = datetime(2026, 6, 1)
    
    data = []
    
    # Day mapping
    days_of_week = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    
    # We generate data in 15-minute intervals (96 intervals per day)
    intervals_per_day = 96
    
    for day_idx in range(num_days):
        current_date = start_date + timedelta(days=day_idx)
        day_of_week = days_of_week[current_date.weekday()]
        is_weekend = current_date.weekday() >= 5
        
        # Day of the month
        date_num = current_date.day
        
        for interval in range(intervals_per_day):
            # Calculate time
            minutes = interval * 15
            hour = minutes // 60
            minute = minutes % 60
            time_str = f"{hour:02d}:{minute:02d}:00"
            
            # Base traffic factors depending on hour (rush hours)
            # Peak 1: 08:00 - 10:00 (hour 8-9)
            # Peak 2: 17:00 - 19:00 (hour 17-18)
            if is_weekend:
                # Weekends: Peak traffic is in afternoon/evening (12 PM - 8 PM)
                if 12 <= hour <= 20:
                    base_volume = np.random.randint(60, 110)
                elif 8 <= hour < 12:
                    base_volume = np.random.randint(40, 75)
                elif 20 < hour <= 23:
                    base_volume = np.random.randint(35, 65)
                else: # late night/early morning
                    base_volume = np.random.randint(5, 25)
            else:
                # Weekdays: Standard commute pattern
                if 8 <= hour <= 9: # Morning rush hour
                    base_volume = np.random.randint(110, 170)
                elif 17 <= hour <= 18: # Evening rush hour
                    base_volume = np.random.randint(120, 190)
                elif 7 <= hour < 8 or 10 <= hour < 12 or 16 <= hour < 17 or 19 <= hour <= 21: # Mid-peak / shoulder
                    base_volume = np.random.randint(70, 110)
                elif 12 <= hour < 16: # Mid-day
                    base_volume = np.random.randint(50, 90)
                else: # Late night / early morning (10 PM to 6 AM)
                    base_volume = np.random.randint(5, 35)
            
            # Apply slight weekday bias (Wed/Thu are busier, Mon/Fri slightly lighter)
            if not is_weekend:
                if day_of_week in ["Wednesday", "Thursday"]:
                    base_volume = int(base_volume * 1.1)
                elif day_of_week == "Monday":
                    base_volume = int(base_volume * 0.95)
            
            # Distribute base volume among vehicle types
            # Cars: ~60-70%
            # Bikes: ~10-20% (lower in heavy rain/night, but here we model standard distributions)
            # Buses: ~5-10% (lower on weekends)
            # Trucks: ~5-15% (lower during rush hour due to restrictions, higher at midday/night)
            
            car_ratio = np.random.uniform(0.60, 0.70)
            bike_ratio = np.random.uniform(0.10, 0.18)
            
            if is_weekend:
                bus_ratio = np.random.uniform(0.02, 0.05)
            else:
                # Buses run more during commute hours
                if (8 <= hour <= 9) or (17 <= hour <= 18):
                    bus_ratio = np.random.uniform(0.08, 0.12)
                else:
                    bus_ratio = np.random.uniform(0.04, 0.08)
                    
            truck_ratio = 1.0 - (car_ratio + bike_ratio + bus_ratio)
            # Ensure truck_ratio is positive
            if truck_ratio < 0.02:
                truck_ratio = 0.05
                # Normalize others
                total_r = car_ratio + bike_ratio + bus_ratio + truck_ratio
                car_ratio /= total_r
                bike_ratio /= total_r
                bus_ratio /= total_r
                truck_ratio /= total_r
            
            # Generate counts based on ratios
            car_count = int(base_volume * car_ratio)
            bike_count = int(base_volume * bike_ratio)
            bus_count = int(base_volume * bus_ratio)
            truck_count = int(base_volume * truck_ratio)
            
            # Ensure counts are at least 0
            car_count = max(0, car_count)
            bike_count = max(0, bike_count)
            bus_count = max(0, bus_count)
            truck_count = max(0, truck_count)
            
            # Recompute total as sum
            total = car_count + bike_count + bus_count + truck_count
            
            # Congestion score calculation for Traffic Situation classification
            # Heavy vehicles (bus, truck) occupy more space and increase congestion disproportionately
            congestion_score = car_count * 1.0 + bike_count * 0.4 + bus_count * 3.2 + truck_count * 2.8
            
            # Add small random noise to make the classification non-trivial for ML models
            congestion_score += np.random.normal(0, 5)
            
            if congestion_score < 40:
                situation = "Low"
            elif congestion_score < 100:
                situation = "Normal"
            elif congestion_score < 180:
                situation = "High"
            else:
                situation = "Heavy"
                
            data.append({
                "Time": time_str,
                "Date": date_num,
                "Day of the week": day_of_week,
                "CarCount": car_count,
                "BikeCount": bike_count,
                "BusCount": bus_count,
                "TruckCount": truck_count,
                "Total": total,
                "Traffic Situation": situation
            })
            
    df = pd.DataFrame(data)
    
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"Dataset generated successfully at: {output_path} (Shape: {df.shape})")
    return df

if __name__ == "__main__":
    generate_traffic_dataset("data/Traffic.csv", num_days=30)
