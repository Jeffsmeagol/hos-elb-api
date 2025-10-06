import math
from datetime import datetime, timedelta
from typing import List, Dict, Any

class HOSPlanner:
    def __init__(self):
        self.avg_speed = 55  # mph
        self.fuel_stop_interval = 1000  # miles
        self.load_unload_time = 1  # hour
        
    def calculate_trip_plan(self, trip_data: Dict) -> Dict[str, Any]:
        distance = self._estimate_distance(
            trip_data['current_location'],
            trip_data['pickup_location'], 
            trip_data['dropoff_location']
        )
        
        driving_time = distance / self.avg_speed
        fuel_stops = math.floor(distance / self.fuel_stop_interval)
        
        segments = self._generate_hos_compliant_segments(
            distance, driving_time, fuel_stops, trip_data['current_cycle_used']
        )
        
        daily_logs = self._generate_daily_logs(segments)
        
        return {
            'trip_id': trip_data.get('id'),
            'total_distance': distance,
            'total_duration': sum(seg['duration'] for seg in segments),
            'estimated_fuel_stops': fuel_stops,
            'segments': segments,
            'daily_logs': daily_logs
        }
    
    def _estimate_distance(self, current: str, pickup: str, dropoff: str) -> float:
        # Simple distance estimation based on location names
        location_distances = {
            ('new york', 'chicago'): 800,
            ('chicago', 'denver'): 1000,
            ('denver', 'los angeles'): 1000,
            ('los angeles', 'seattle'): 1100,
            ('seattle', 'chicago'): 2000,
        }
        
        # Simple lookup
        route_key = (current.lower(), dropoff.lower())
        for key, dist in location_distances.items():
            if current.lower() in key and dropoff.lower() in key:
                return dist
                
        return 500  # default distance
    
    def _generate_hos_compliant_segments(self, distance: float, driving_time: float, fuel_stops: int, current_cycle_used: float) -> List[Dict]:
        segments = []
        current_time = datetime.now().replace(hour=6, minute=0, second=0, microsecond=0)
        remaining_distance = distance
        remaining_driving_time = driving_time
        
        # Account for current cycle usage
        driving_time_used = min(current_cycle_used, 11)
        on_duty_time = min(current_cycle_used, 14)
        
        # Initial on-duty for pre-trip
        segments.append({
            'segment_type': 'on_duty',
            'duration': 0.5,
            'location': 'Start Location',
            'description': 'Pre-trip inspection and vehicle check'
        })
        on_duty_time += 0.5
        
        # Add pickup activity
        segments.append({
            'segment_type': 'on_duty',
            'duration': self.load_unload_time,
            'location': 'Pickup Location',
            'description': 'Loading cargo'
        })
        on_duty_time += self.load_unload_time
        
        driving_segment_count = 0
        while remaining_driving_time > 0 and driving_time_used < 11:
            # Check if we need a 30-minute break (after 8 hours of driving)
            if driving_time_used >= 8 and driving_segment_count > 0:
                segments.append({
                    'segment_type': 'rest_break',
                    'duration': 0.5,
                    'location': 'Rest Area',
                    'description': '30-minute break required after 8 hours driving'
                })
                on_duty_time += 0.5
                driving_time_used = 0  # Reset driving time after break
                driving_segment_count = 0
            
            # Check 14-hour window
            if on_duty_time >= 14:
                segments.append({
                    'segment_type': 'off_duty',
                    'duration': 10,
                    'location': 'Rest Stop',
                    'description': '10-hour off-duty break (14-hour window reached)'
                })
                driving_time_used = 0
                on_duty_time = 0
                driving_segment_count = 0
            
            # Calculate next driving segment
            max_drive_segment = min(8 - driving_segment_count, 11 - driving_time_used, remaining_driving_time)
            if max_drive_segment <= 0:
                break
                
            segment_drive_time = max_drive_segment
            segment_distance = segment_drive_time * self.avg_speed
            
            segments.append({
                'segment_type': 'driving',
                'duration': segment_drive_time,
                'location': f'Route Segment {len([s for s in segments if s["segment_type"] == "driving"]) + 1}',
                'description': f'Driving {segment_distance:.1f} miles',
                'distance_covered': segment_distance
            })
            
            driving_time_used += segment_drive_time
            on_duty_time += segment_drive_time
            remaining_driving_time -= segment_drive_time
            remaining_distance -= segment_distance
            driving_segment_count += segment_drive_time
            
            # Add fuel stop if needed
            if fuel_stops > 0 and len([s for s in segments if 'fuel' in s.get('description', '').lower()]) < fuel_stops:
                segments.append({
                    'segment_type': 'on_duty',
                    'duration': 0.5,
                    'location': 'Fuel Station',
                    'description': 'Refueling and vehicle check'
                })
                on_duty_time += 0.5
        
        # Add dropoff activity
        segments.append({
            'segment_type': 'on_duty',
            'duration': self.load_unload_time,
            'location': 'Dropoff Location',
            'description': 'Unloading cargo and paperwork'
        })
        
        # Final off-duty
        segments.append({
            'segment_type': 'off_duty',
            'duration': 10,
            'location': 'Destination',
            'description': '10-hour off-duty break'
        })
        
        return segments
    
    def _generate_daily_logs(self, segments: List[Dict]) -> List[Dict]:
        daily_logs = []
        current_date = datetime.now()
        
        # Calculate total miles for first day
        first_day_miles = sum(seg.get('distance_covered', 0) for seg in segments if seg.get('distance_covered', 0) > 0)
        
        # Create first day log
        first_day_log = {
            'log_date': current_date.strftime('%Y-%m-%d'),
            'total_miles': first_day_miles,
            'vehicle_number': 'TRUCK001',
            'carrier_name': 'Demo Carrier Inc.',
            'grid_data': self._create_grid_data(segments, 0),
            'remarks': 'Day 1 - Main driving segment with HOS-compliant breaks'
        }
        daily_logs.append(first_day_log)
        
        # Check if we need a second day (simplified logic)
        total_driving_time = sum(seg['duration'] for seg in segments if seg['segment_type'] == 'driving')
        if total_driving_time > 8:  # If more than 8 hours driving, create second day
            next_day = current_date + timedelta(days=1)
            second_day_log = {
                'log_date': next_day.strftime('%Y-%m-%d'),
                'total_miles': first_day_miles * 0.3,  # Simplified
                'vehicle_number': 'TRUCK001',
                'carrier_name': 'Demo Carrier Inc.',
                'grid_data': self._create_grid_data(segments, 1),
                'remarks': 'Day 2 - Completion of trip and final delivery'
            }
            daily_logs.append(second_day_log)
            
        return daily_logs
    
    def _create_grid_data(self, segments: List[Dict], day_index: int) -> List[Dict]:
        grid_data = []
        
        # Simplified grid data generation for demo
        if day_index == 0:  # First day
            status_pattern = [
                ('off_duty', 6),      # 12AM-6AM: Off duty
                ('on_duty', 2),       # 6AM-8AM: On duty (pre-trip, loading)
                ('driving', 6),       # 8AM-2PM: Driving
                ('on_duty', 0.5),     # 2PM-2:30PM: Fuel stop
                ('driving', 4),       # 2:30PM-6:30PM: Driving
                ('rest_break', 0.5),  # 6:30PM-7PM: 30-min break
                ('driving', 2),       # 7PM-9PM: Driving
                ('on_duty', 1),       # 9PM-10PM: Unloading
                ('off_duty', 2)       # 10PM-12AM: Off duty
            ]
        else:  # Second day
            status_pattern = [
                ('off_duty', 10),     # 12AM-10AM: Off duty (sleeper)
                ('on_duty', 1),       # 10AM-11AM: On duty
                ('driving', 4),       # 11AM-3PM: Driving
                ('on_duty', 1),       # 3PM-4PM: Final delivery
                ('off_duty', 8)       # 4PM-12AM: Off duty
            ]
        
        current_hour = 0
        for status, duration in status_pattern:
            for hour in range(int(duration)):
                if current_hour < 24:
                    grid_data.append({
                        'hour': current_hour,
                        'status': status,
                        'label': f"{current_hour:02d}:00"
                    })
                    current_hour += 1
        
        # Fill remaining hours with off_duty
        while current_hour < 24:
            grid_data.append({
                'hour': current_hour,
                'status': 'off_duty',
                'label': f"{current_hour:02d}:00"
            })
            current_hour += 1
            
        return grid_data