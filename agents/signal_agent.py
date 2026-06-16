class SmartSignalControlAgent:
    """
    SmartSignalControlAgent dynamically optimizes green light durations for a 4-lane junction
    based on real-time vehicle counts, ensuring minimum safety timings and maximum limits.
    """
    def __init__(self):
        pass
        
    def calculate_signal_timings(self, lanes_dict, min_green=10, max_green=60, total_cycle=120):
        """
        Calculates green light durations for a 4-lane junction.
        
        Args:
            lanes_dict (dict): Dictionary mapping lane name -> vehicle count.
            min_green (int): Minimum safe green light time in seconds.
            max_green (int): Maximum green light time limit in seconds.
            total_cycle (int): Total cycle duration in seconds.
            
        Returns:
            dict: Lane name -> Green light duration (seconds) and reasoning logs.
        """
        lanes = list(lanes_dict.keys())
        counts = list(lanes_dict.values())
        total_vehicles = sum(counts)
        num_lanes = len(lanes)
        
        reasoning_logs = []
        reasoning_logs.append(f"Analyzing junction flow with total active vehicle count: {total_vehicles}.")
        
        # Guard: If no vehicles, divide equally
        if total_vehicles == 0:
            equal_time = total_cycle // num_lanes
            reasoning_logs.append("No active vehicles detected. Distributing green phases equally across all lanes.")
            return {
                "timings": {lane: equal_time for lane in lanes},
                "logs": reasoning_logs
            }
            
        # Allocate minimum green to each lane
        timings = {lane: min_green for lane in lanes}
        allocated_base = min_green * num_lanes
        
        if allocated_base > total_cycle:
            # Under extreme configurations where min_green * num_lanes > total_cycle
            reasoning_logs.append("Warning: Minimum safe green requirements exceed total cycle budget. Overriding cycle budget.")
            return {
                "timings": timings,
                "logs": reasoning_logs
            }
            
        remaining_budget = total_cycle - allocated_base
        reasoning_logs.append(f"Allocated {min_green}s safety phase to each of the {num_lanes} lanes. Remaining timing budget: {remaining_budget}s.")
        
        # Distribute remaining budget proportionally
        for lane, count in lanes_dict.items():
            proportion = count / total_vehicles
            proportional_time = round(proportion * remaining_budget)
            timings[lane] += proportional_time
            
        # Verify if any lane exceeds max_green and cap/redistribute if so
        overlimit = True
        iterations = 0
        
        while overlimit and iterations < 10:
            overlimit = False
            excess_time = 0
            capped_lanes = []
            active_lanes = []
            
            for lane in lanes:
                if timings[lane] > max_green:
                    excess_time += (timings[lane] - max_green)
                    timings[lane] = max_green
                    capped_lanes.append(lane)
                    overlimit = True
                else:
                    active_lanes.append(lane)
                    
            if excess_time > 0 and active_lanes:
                reasoning_logs.append(f"Capping lanes {capped_lanes} at max green of {max_green}s. Redistributing excess {excess_time}s across lanes: {active_lanes}.")
                # Redistribute excess proportionally to active lanes based on traffic counts
                active_vehicles = sum(lanes_dict[l] for l in active_lanes)
                if active_vehicles > 0:
                    for lane in active_lanes:
                        prop = lanes_dict[lane] / active_vehicles
                        timings[lane] += round(prop * excess_time)
                else:
                    # Distribute equally
                    for lane in active_lanes:
                        timings[lane] += round(excess_time / len(active_lanes))
            else:
                break
            iterations += 1
            
        # Ensure exact match with total_cycle budget due to rounding errors
        final_total = sum(timings.values())
        diff = total_cycle - final_total
        if diff != 0 and num_lanes > 0:
            # Adjust the lane with the highest count to maintain cycle consistency
            highest_lane = max(lanes_dict, key=lanes_dict.get)
            timings[highest_lane] += diff
            reasoning_logs.append(f"Adjusted final round-off variance of {diff}s on priority lane '{highest_lane}'.")
            
        for lane in lanes:
            reasoning_logs.append(f"Lane {lane}: {lanes_dict[lane]} vehicles -> Green Phase allocated: {timings[lane]}s.")
            
        return {
            "timings": timings,
            "logs": reasoning_logs
        }

if __name__ == "__main__":
    # Test timings
    agent = SmartSignalControlAgent()
    lanes = {'Lane A': 50, 'Lane B': 20, 'Lane C': 10, 'Lane D': 60}
    result = agent.calculate_signal_timings(lanes)
    print("Timings:", result["timings"])
    print("\nLogs:")
    for log in result["logs"]:
        print(log)
