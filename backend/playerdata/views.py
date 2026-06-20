import requests as http_requests
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import PlayerProfile, BattleLog
from .serializers import PlayerProfileSerializer, BattleLogSerializer
from . import services


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_player(request, tag):
    """
    Fetch player profile from Clash Royale API, save/update in DB,
    then return the stored data.
    """
    try:
        # 1. Fetch fresh data from Royale API
        raw = services.fetch_player_profile(tag)
        parsed = services.parse_profile_data(raw)

        # 2. Upsert into database
        clean_tag = tag.strip().upper().lstrip('#')
        profile, _created = PlayerProfile.objects.update_or_create(
            tag=clean_tag,
            defaults={**parsed, 'fetched_by': request.user},
        )

        # 3. Return serialized response
        serializer = PlayerProfileSerializer(profile)
        return Response(serializer.data)

    except http_requests.exceptions.HTTPError as e:
        if e.response is not None and e.response.status_code == 404:
            return Response(
                {'error': 'Player not found. Check the tag and try again.'},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(
            {'error': 'Clash Royale API error. Try again later.'},
            status=status.HTTP_502_BAD_GATEWAY,
        )
    except http_requests.exceptions.RequestException:
        return Response(
            {'error': 'Could not reach Clash Royale API. Try again later.'},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_battles(request, tag):
    """
    Fetch battle log from Royale API, save new battles to DB,
    return full stored history for this player.
    """
    try:
        clean_tag = tag.strip().upper().lstrip('#')

        # Ensure profile exists
        profile = PlayerProfile.objects.filter(tag=clean_tag).first()
        if not profile:
            return Response(
                {'error': 'Fetch the player profile first.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Fetch battle log
        raw_battles = services.fetch_battle_log(tag)

        # Save new battles (skip duplicates via unique_together)
        saved = 0
        for battle in raw_battles:
            parsed = services.parse_battle_entry(battle, tag)
            _, created = BattleLog.objects.get_or_create(
                profile=profile,
                battle_time=parsed['battle_time'],
                battle_type=parsed['battle_type'],
                defaults=parsed,
            )
            if created:
                saved += 1

        # Return all stored battles for this player
        battles = profile.battles.all()
        serializer = BattleLogSerializer(battles, many=True)
        return Response({
            'new_battles_saved': saved,
            'total_battles': battles.count(),
            'battles': serializer.data,
        })

    except http_requests.exceptions.HTTPError:
        return Response(
            {'error': 'Clash Royale API error. Try again later.'},
            status=status.HTTP_502_BAD_GATEWAY,
        )
    except http_requests.exceptions.RequestException:
        return Response(
            {'error': 'Could not reach Clash Royale API. Try again later.'},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )