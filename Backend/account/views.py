from rest_framework import status
from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import permission_classes
from .serializers import UserSerializer ,ProfileSerializer
from rest_framework_simplejwt.tokens import RefreshToken



@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_profile(request):
    serializer=UserSerializer(request.user)
    return Response(serializer.data)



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

        return Response({
            'message': 'Profile updated successfully',
            'user': serializer.data
        }, status=status.HTTP_200_OK)

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )





@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser, JSONParser])
def register(request):
    serializer = UserSerializer(data=request.data, context={'request': request})
    if serializer.is_valid():
        user = serializer.save()
        return Response(
            {
                'message': 'Registration successful',
                'user': UserSerializer(user, context={'request': request}).data,
            },
            status=status.HTTP_201_CREATED,
        )
    print(serializer.errors)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout(request):
    try:
        refresh_token=request.data.get('refresh')
        token=RefreshToken(refresh_token)
        token.blacklist()

        return Response({'Message':"Logout Successfull"},status=status.HTTP_200_OK)

    except Exception:
        return Response(

            {"error": "Invalid refresh token"},
            status=status.HTTP_400_BAD_REQUEST

        )
    