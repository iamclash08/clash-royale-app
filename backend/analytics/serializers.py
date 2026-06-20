from rest_framework import serializers
from .models import Report


class ReportSerializer(serializers.ModelSerializer):
    player_tag = serializers.CharField(source='profile.tag', read_only=True)
    player_name = serializers.CharField(source='profile.name', read_only=True)

    class Meta:
        model = Report
        fields = (
            'id', 'player_tag', 'player_name', 'created_at',
            'report_data',
        )


class ReportListSerializer(serializers.ModelSerializer):
    player_tag = serializers.CharField(source='profile.tag', read_only=True)
    player_name = serializers.CharField(source='profile.name', read_only=True)

    class Meta:
        model = Report
        fields = ('id', 'player_tag', 'player_name', 'created_at')