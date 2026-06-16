class EmergencyVehiclePriorityAgent:
    """
    EmergencyVehiclePriorityAgent monitors intersections for emergency vehicles (ambulances, fire trucks,
    police vehicles) and overrides standard signal patterns to grant immediate clearance.
    """
    def __init__(self):
        pass
        
    def check_and_override(self, standard_timings, emergency_status, total_cycle=120):
        """
        Checks for emergency vehicles and overrides timings if necessary.
        
        Args:
            standard_timings (dict): Normal signal times (Lane -> seconds)
            emergency_status (dict): Nested dictionary with emergency flags.
                                     e.g., {
                                         'Lane A': {'ambulance': False, 'fire_truck': False, 'police': False},
                                         ...
                                     }
            total_cycle (int): Target cycle time in seconds.
                                     
        Returns:
            dict: Overridden timings, override status, priority lane, emergency logs, and routing plan.
        """
        override_active = False
        priority_lane = None
        active_emergencies = []
        logs = []
        
        # Check for emergency vehicles in all lanes
        for lane, status in emergency_status.items():
            vehicles = [v_type for v_type, active in status.items() if active]
            if vehicles:
                override_active = True
                priority_lane = lane
                active_emergencies.extend([(lane, v) for v in vehicles])
                logs.append(f"CRITICAL: Emergency vehicle ({'/'.join(vehicles)}) detected on **{lane}**!")
                
        # If no emergencies, return standard timings
        if not override_active:
            return {
                "override_active": False,
                "priority_lane": None,
                "timings": standard_timings,
                "logs": ["No emergency vehicles detected. Running standard signal matrix."],
                "plan": "Standard signal cycle in operation. No emergency intervention required."
            }
            
        # If there are multiple lanes with emergency vehicles, prioritize the first one detected
        # In a production system, this could prioritize by vehicle type (e.g. Ambulance > Police)
        logs.append(f"EMERGENCY OVERRIDE ACTIVATED: Prioritizing lane **{priority_lane}**.")
        
        # Calculate override timings
        # Priority lane gets green light, other lanes are held at red for safety
        overridden_timings = {}
        for lane in standard_timings.keys():
            if lane == priority_lane:
                # Priority lane gets green (e.g., 45-60 seconds or full cycle if needed, let's give it 60 seconds)
                overridden_timings[lane] = 60
                logs.append(f"Lane {lane} (Emergency Priority) allocated green phase of 60s.")
            else:
                # Other lanes get 0 or a bare minimum safety threshold (e.g., 0 for instant stop)
                overridden_timings[lane] = 0
                logs.append(f"Lane {lane} set to RED (0s green phase) to hold standard traffic.")
                
        # Fill remaining cycle time with standard proportions or keep held for emergency passage
        # Adjust the sum of green times to equal total cycle by holding/redistributing
        remaining_cycle = total_cycle - sum(overridden_timings.values())
        if remaining_cycle > 0 and len(standard_timings) > 1:
            # Let's distribute remaining time to the other lanes after the emergency passes (which we model as remaining cycle)
            other_lanes = [l for l in standard_timings.keys() if l != priority_lane]
            share = remaining_cycle // len(other_lanes)
            for lane in other_lanes:
                overridden_timings[lane] = share
                logs.append(f"Lane {lane} scheduled for {share}s green phase following emergency clearance.")
                
            # Adjust rounding
            diff = total_cycle - sum(overridden_timings.values())
            if diff != 0:
                overridden_timings[other_lanes[0]] += diff
        
        # Generate emergency traffic plan
        emergencies_str = ", ".join([f"{v} on {l}" for l, v in active_emergencies])
        plan = f"""### 🚨 Emergency Clearance Plan: {priority_lane} Priority

**Incident Details:** Active {emergencies_str} detected.

1. **Phase Override**: All standard signal schedules are suspended.
2. **Corridor Lock**: Lanes intersecting with {priority_lane} are placed on immediate RED phase to prevent gridlock.
3. **Clear Path Activation**: Lane {priority_lane} is granted an immediate, extended GREEN phase of 60 seconds.
4. **IoT Broadcast**: Dynamic roadside signage is flashing: *"EMERGENCY VEHICLE PASSING - MOVE TO SIDE"*.
5. **Rerouting Advisory**: Surrounding junctions are advised to hold flow heading toward {priority_lane} to prevent bottleneck accumulation.
"""
        
        return {
            "override_active": True,
            "priority_lane": priority_lane,
            "timings": overridden_timings,
            "logs": logs,
            "plan": plan
        }

if __name__ == "__main__":
    agent = EmergencyVehiclePriorityAgent()
    standard = {'Lane A': 30, 'Lane B': 15, 'Lane C': 10, 'Lane D': 40}
    emergencies = {
        'Lane A': {'ambulance': False, 'fire_truck': False, 'police': False},
        'Lane B': {'ambulance': True, 'fire_truck': False, 'police': False},
        'Lane C': {'ambulance': False, 'fire_truck': False, 'police': False},
        'Lane D': {'ambulance': False, 'fire_truck': False, 'police': False}
    }
    res = agent.check_and_override(standard, emergencies)
    print("Overridden Timings:", res["timings"])
    print("\nPlan:")
    print(res["plan"])
