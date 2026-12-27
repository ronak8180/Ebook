# Currently, /api/ebooks/ returns all ebooks at once. Pagination will return a limited number of ebooks per page.

from rest_framework.pagination import PageNumberPagination


class EbookPagination(PageNumberPagination):
    page_size = 5
    page_size_query_param = 'page_size'
    max_page_size = 20