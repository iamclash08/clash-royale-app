import requests as http_requests
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from playerdata.models import PlayerProfile
from .models import AISuggestion
from . import services


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def get_suggestion(request, tag):
    """
    Generate AI-powered strategy suggestions for the given player.
    Player profile must exist in the database already.
    """
    clean_tag = tag.strip().upper().lstrip('#')
    profile = PlayerProfile.objects.filter(tag=clean_tag).first()

    if not profile:
        return Response(
            {'error': 'Player not found in database. Fetch profile first.'},
            status=status.HTTP_404_NOT_FOUND,
        )

    try:
        suggestion_text, prompt_used = services.get_ai_suggestion(profile)

        # Cache the suggestion
        ai_suggestion = AISuggestion.objects.create(
            profile=profile,
            requested_by=request.user,
            suggestion=suggestion_text,
            prompt_used=prompt_used,
        )

        return Response({
            'id': ai_suggestion.id,
            'player_tag': clean_tag,
            'player_name': profile.name,
            'suggestion': suggestion_text,
            'created_at': ai_suggestion.created_at,
        }, status=status.HTTP_201_CREATED)

    except http_requests.exceptions.RequestException:
        return Response(
            {'error': 'AI service unavailable. Try again later.'},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def list_suggestions(request, tag):
    """List previous AI suggestions for a player."""
    clean_tag = tag.strip().upper().lstrip('#')
    suggestions = AISuggestion.objects.filter(
        profile__tag=clean_tag,
        requested_by=request.user,
    )[:10]

    data = [
        {
            'id': s.id,
            'suggestion': s.suggestion,
            'created_at': s.created_at,
        }
        for s in suggestions
    ]
    return Response(data)