"""
In-memory storage for demo purposes
"""
from datetime import datetime
from typing import Dict, List, Any, Optional

# In-memory storage dictionaries
trips_storage = {}
trip_plans_storage = {}
driving_segments_storage = {}
daily_logs_storage = {}

# ID counters
trip_id_counter = 1
trip_plan_id_counter = 1
segment_id_counter = 1
log_id_counter = 1

class Storage:
    @staticmethod
    def create_trip(trip_data: Dict) -> Dict:
        global trip_id_counter
        trip_id = trip_id_counter
        trip_id_counter += 1
        
        trip = {
            'id': trip_id,
            'current_location': trip_data['current_location'],
            'pickup_location': trip_data['pickup_location'],
            'dropoff_location': trip_data['dropoff_location'],
            'current_cycle_used': trip_data['current_cycle_used'],
            'created_at': datetime.now().isoformat()
        }
        trips_storage[trip_id] = trip
        return trip
    
    @staticmethod
    def get_trip(trip_id: int) -> Optional[Dict]:
        return trips_storage.get(trip_id)
    
    @staticmethod
    def create_trip_plan(trip_plan_data: Dict) -> Dict:
        global trip_plan_id_counter
        trip_plan_id = trip_plan_id_counter
        trip_plan_id_counter += 1
        
        trip_plan = {
            'id': trip_plan_id,
            **trip_plan_data,
            'created_at': datetime.now().isoformat()
        }
        trip_plans_storage[trip_plan_id] = trip_plan
        return trip_plan
    
    @staticmethod
    def get_trip_plan(trip_plan_id: int) -> Optional[Dict]:
        return trip_plans_storage.get(trip_plan_id)
    
    @staticmethod
    def create_driving_segments(segments_data: List[Dict], trip_plan_id: int) -> List[Dict]:
        global segment_id_counter
        segments = []
        
        for segment_data in segments_data:
            segment_id = segment_id_counter
            segment_id_counter += 1
            
            segment = {
                'id': segment_id,
                'trip_plan_id': trip_plan_id,
                **segment_data
            }
            driving_segments_storage[segment_id] = segment
            segments.append(segment)
        
        return segments
    
    @staticmethod
    def get_segments_by_trip_plan(trip_plan_id: int) -> List[Dict]:
        return [
            segment for segment in driving_segments_storage.values()
            if segment['trip_plan_id'] == trip_plan_id
        ]
    
    @staticmethod
    def create_daily_logs(logs_data: List[Dict], trip_plan_id: int) -> List[Dict]:
        global log_id_counter
        logs = []
        
        for log_data in logs_data:
            log_id = log_id_counter
            log_id_counter += 1
            
            log = {
                'id': log_id,
                'trip_plan_id': trip_plan_id,
                **log_data
            }
            daily_logs_storage[log_id] = log
            logs.append(log)
        
        return logs
    
    @staticmethod
    def get_logs_by_trip_plan(trip_plan_id: int) -> List[Dict]:
        return [
            log for log in daily_logs_storage.values()
            if log['trip_plan_id'] == trip_plan_id
        ]
    
    @staticmethod
    def get_all_trips() -> List[Dict]:
        return list(trips_storage.values())
    
    @staticmethod
    def clear_storage():
        """Clear all storage for testing/demo reset"""
        global trips_storage, trip_plans_storage, driving_segments_storage, daily_logs_storage
        global trip_id_counter, trip_plan_id_counter, segment_id_counter, log_id_counter
        
        trips_storage.clear()
        trip_plans_storage.clear()
        driving_segments_storage.clear()
        daily_logs_storage.clear()
        
        trip_id_counter = 1
        trip_plan_id_counter = 1
        segment_id_counter = 1
        log_id_counter = 1