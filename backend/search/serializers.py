from rest_framework import serializers
from .models import RecentSearch

class BulkRecentSearchSerializer(serializers.Serializer):
    query = serializers.CharField()

class BulkStoreRecentSearchSerializer(serializers.Serializer):
    searches = BulkRecentSearchSerializer(many=True)

class RecentSearchSerializer(serializers.ModelSerializer):
    class Meta:
        model = RecentSearch
        fields = ["id", "user", "query", "timestamp"]
