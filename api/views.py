from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .serializers import TripSerializer, TripPlanSerializer
from .services import HOSPlanner
from .storage import Storage

class TripViewSet(viewsets.ViewSet):
    """
    ViewSet for handling trip operations with in-memory storage
    """
    
    def list(self, request):
        """Get all trips"""
        trips = Storage.get_all_trips()
        return Response(trips)
    
    def create(self, request):
        """Create a new trip"""
        serializer = TripSerializer(data=request.data)
        if serializer.is_valid():
            trip = Storage.create_trip(serializer.validated_data)
            return Response(trip, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def retrieve(self, request, pk=None):
        """Get a specific trip"""
        trip = Storage.get_trip(int(pk))
        if trip:
            return Response(trip)
        return Response({'error': 'Trip not found'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=False, methods=['post'])
    def plan_trip(self, request):
        """Plan a trip with HOS-compliant schedule"""
        serializer = TripSerializer(data=request.data)
        if serializer.is_valid():
            # Create trip record
            trip = Storage.create_trip(serializer.validated_data)
            
            # Generate trip plan using HOS rules
            planner = HOSPlanner()
            plan_data = planner.calculate_trip_plan(trip)
            
            # Create trip plan with segments and logs
            trip_plan = Storage.create_trip_plan({
                'trip_id': trip['id'],
                'total_distance': plan_data['total_distance'],
                'total_duration': plan_data['total_duration'],
                'estimated_fuel_stops': plan_data['estimated_fuel_stops']
            })
            
            # Create driving segments
            segments = Storage.create_driving_segments(
                plan_data['segments'], 
                trip_plan['id']
            )
            
            # Create daily logs
            daily_logs = Storage.create_daily_logs(
                plan_data['daily_logs'],
                trip_plan['id']
            )
            
            # Prepare response
            response_data = {
                **trip_plan,
                'segments': segments,
                'daily_logs': daily_logs
            }
            
            return Response(response_data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['get'])
    def trip_plan(self, request, pk=None):
        """Get trip plan for a specific trip"""
        trip_plans = [
            plan for plan in Storage.trip_plans_storage.values() 
            if plan.get('trip_id') == int(pk)
        ]
        
        if trip_plans:
            trip_plan = trip_plans[0]  # Get first matching trip plan
            trip_plan_id = trip_plan['id']
            
            # Get related segments and logs
            segments = Storage.get_segments_by_trip_plan(trip_plan_id)
            daily_logs = Storage.get_logs_by_trip_plan(trip_plan_id)
            
            response_data = {
                **trip_plan,
                'segments': segments,
                'daily_logs': daily_logs
            }
            
            return Response(response_data)
        
        return Response({'error': 'Trip plan not found'}, status=status.HTTP_404_NOT_FOUND)

class SystemViewSet(viewsets.ViewSet):
    """
    System operations for demo purposes
    """
    
    @action(detail=False, methods=['get'])
    def status(self, request):
        """Get system status and storage counts"""
        status_info = {
            'trips_count': len(Storage.trips_storage),
            'trip_plans_count': len(Storage.trip_plans_storage),
            'segments_count': len(Storage.driving_segments_storage),
            'logs_count': len(Storage.daily_logs_storage),
            'message': 'HOS Trip Planner API is running with in-memory storage'
        }
        return Response(status_info)
    
    @action(detail=False, methods=['post'])
    def reset(self, request):
        """Reset all storage (for demo/testing)"""
        Storage.clear_storage()
        return Response({'message': 'All storage cleared'})
    
    @action(detail=False, methods=['get'])
    def sample_data(self, request):
        """Get sample data structure for frontend testing"""
        sample_trip = {
            'current_location': 'New York, NY',
            'pickup_location': 'Chicago, IL', 
            'dropoff_location': 'Los Angeles, CA',
            'current_cycle_used': 25.5
        }
        return Response(sample_trip)