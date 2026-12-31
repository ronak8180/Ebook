
from rest_framework import status
from rest_framework.decorators import (
    api_view,
    permission_classes,
    parser_classes
)
from rest_framework.parsers import (
    FormParser,
    JSONParser,
    MultiPartParser
)
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated

from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError

from .serializers import UserSerializer, ProfileSerializer


# ---------------------------------------------------------
# 1. GET USER PROFILE
# ---------------------------------------------------------

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_profile(request):

    serializer = UserSerializer(request.user)

    return Response(
        serializer.data,
        status=status.HTTP_200_OK
    )


# ---------------------------------------------------------
# 2. UPDATE USER PROFILE
# ---------------------------------------------------------

@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser, JSONParser])
def update_profile(request):

    serializer = ProfileSerializer(
        instance=request.user,
        data=request.data,
        partial=True
    )

    if serializer.is_valid():

        serializer.save()

        return Response(
            {
                'message': 'Profile updated successfully',
                'user': serializer.data
            },
            status=status.HTTP_200_OK
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )


# ---------------------------------------------------------
# 3. USER REGISTRATION
# ---------------------------------------------------------

@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser, JSONParser])
def register(request):

    serializer = UserSerializer(
        data=request.data,
        context={'request': request}
    )

    if serializer.is_valid():

        user = serializer.save()

        return Response(
            {
                'message': 'Registration successful',
                'user': UserSerializer(
                    user,
                    context={'request': request}
                ).data
            },
            status=status.HTTP_201_CREATED
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )


# ---------------------------------------------------------
# 4. USER LOGOUT
# ---------------------------------------------------------

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout(request):

    refresh_token = request.data.get('refresh')

    if not refresh_token:
        return Response(
            {'error': 'Refresh token is required'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:

        token = RefreshToken(refresh_token)
        token.blacklist()

        return Response(
            {'message': 'Logout successful'},
            status=status.HTTP_200_OK
        )

    except TokenError:

        return Response(
            {'error': 'Invalid or expired refresh token'},
            status=status.HTTP_400_BAD_REQUEST
        )
