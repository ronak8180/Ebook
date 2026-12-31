
from django.shortcuts import get_object_or_404
from django.http import FileResponse
from django.db.models import Q

from rest_framework import status
from rest_framework.decorators import (
    api_view,
    permission_classes,
    parser_classes
)
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response

from .models import Ebook
from .serializers import EbookSerializer, AdminEbookSerializer
from .pagination import EbookPagination
from library.models import Library


# ---------------------------------------------------------
# 1. GET ALL EBOOKS WITH SEARCH, FILTER AND PAGINATION
# ---------------------------------------------------------

@api_view(['GET'])
def get_ebook(request):

    ebooks = Ebook.objects.select_related(
        'catogeory'
    ).filter(is_active=True)

    search = request.GET.get('search')

    if search:
        ebooks = ebooks.filter(
            Q(title__icontains=search) |
            Q(author__icontains=search)
        )

    category = request.GET.get('category')

    if category:
        ebooks = ebooks.filter(catogeory_id=category)

    min_price = request.GET.get('min_price')

    if min_price:
        ebooks = ebooks.filter(price__gte=min_price)

    max_price = request.GET.get('max_price')

    if max_price:
        ebooks = ebooks.filter(price__lte=max_price)

    ordering = request.GET.get('ordering')

    if ordering in ['price', '-price', '-created_at']:
        ebooks = ebooks.order_by(ordering)

    paginator = EbookPagination()

    paginated_ebooks = paginator.paginate_queryset(
        ebooks,
        request
    )

    serializer = EbookSerializer(
        paginated_ebooks,
        many=True,
        context={'request': request}
    )

    return paginator.get_paginated_response(serializer.data)


# ---------------------------------------------------------
# 2. GET EBOOK DETAILS
# ---------------------------------------------------------

@api_view(['GET'])
def get_ebook_detail(request, id):

    ebook = get_object_or_404(
        Ebook.objects.select_related('catogeory'),
        id=id,
        is_active=True
    )

    serializer = EbookSerializer(
        ebook,
        context={'request': request}
    )

    return Response(
        serializer.data,
        status=status.HTTP_200_OK
    )


# ---------------------------------------------------------
# 3. ADD EBOOK (ADMIN ONLY)
# ---------------------------------------------------------

@api_view(['POST'])
@permission_classes([IsAdminUser])
@parser_classes([MultiPartParser, FormParser])
def add_ebook(request):

    serializer = AdminEbookSerializer(
        data=request.data
    )

    if serializer.is_valid():

        serializer.save()

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )


# ---------------------------------------------------------
# 4. UPDATE EBOOK (ADMIN ONLY)
# ---------------------------------------------------------

@api_view(['PUT', 'PATCH'])
@permission_classes([IsAdminUser])
@parser_classes([MultiPartParser, FormParser])
def update_ebook(request, id):

    ebook = get_object_or_404(Ebook, id=id)

    serializer = AdminEbookSerializer(
        ebook,
        data=request.data,
        partial=True
    )

    if serializer.is_valid():

        serializer.save()

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )


# ---------------------------------------------------------
# 5. DELETE EBOOK (ADMIN ONLY)
# ---------------------------------------------------------

@api_view(['DELETE'])
@permission_classes([IsAdminUser])
def delete_ebook(request, id):

    ebook = get_object_or_404(Ebook, id=id)

    ebook.delete()

    return Response(
        {'message': 'Ebook deleted successfully'},
        status=status.HTTP_200_OK
    )


# ---------------------------------------------------------
# 6. DOWNLOAD EBOOK PDF
# ---------------------------------------------------------

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def download_ebook(request, id):

    ebook = get_object_or_404(
        Ebook,
        id=id,
        is_active=True
    )

    # Admin can access all active ebooks
    if request.user.is_staff:
        pass

    # Free ebooks can be downloaded by authenticated users
    elif ebook.price <= 0:
        pass

    # Paid ebooks require successful purchase
    elif not Library.objects.filter(
        user=request.user,
        ebook=ebook
    ).exists():

        return Response(
            {'error': 'You have not purchased this ebook'},
            status=status.HTTP_403_FORBIDDEN
        )

    return FileResponse(
        ebook.pdf_file.open('rb'),
        as_attachment=True,
        filename=f"{ebook.title}.pdf"
    )
