from rest_framework import serializers

class TripSerializer(serializers.Serializer):
    current_location = serializers.CharField(max_length=255)
    pickup_location = serializers.CharField(max_length=255)
    dropoff_location = serializers.CharField(max_length=255)
    current_cycle_used = serializers.FloatField(min_value=0, max_value=70)

class DrivingSegmentSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    segment_type = serializers.CharField()
    duration = serializers.FloatField()
    location = serializers.CharField()
    description = serializers.CharField(required=False)
    distance_covered = serializers.FloatField(default=0)

class DailyLogSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    log_date = serializers.CharField()
    total_miles = serializers.FloatField()
    vehicle_number = serializers.CharField()
    carrier_name = serializers.CharField()
    grid_data = serializers.ListField(child=serializers.DictField())
    remarks = serializers.CharField()

class TripPlanSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    trip_id = serializers.IntegerField(required=False)
    total_distance = serializers.FloatField()
    total_duration = serializers.FloatField()
    estimated_fuel_stops = serializers.IntegerField()
    segments = DrivingSegmentSerializer(many=True)
    daily_logs = DailyLogSerializer(many=True)
    created_at = serializers.CharField(required=False)