from django.utils import timezone
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework import permissions

from . import client
from products.serializers import Product, ProductSerializer
from .models import RecentSearch
from .serializers import RecentSearchSerializer, BulkStoreRecentSearchSerializer


# class SearchListView(generics.GenericAPIView):
#     queryset = Product.objects.all()
#     serializer_class = ProductSerializer

#     def get(self, request, *args, **kwargs):
#         user = None
#         if request.user.is_authenticated:
#             user = request.user.username
#         query = request.GET.get("q")
#         public = str(request.GET.get("public")) != "0"
#         tag = request.GET.get("tag") or None
#         if not query:
#             return Response("", status=400)
#         # results = client.perform_search(query, tags=tag, user=user, public=public)
#         results = client.perform_search(query, tags=tag, public=public)
#         return Response(results)


# class SearchListOldView(generics.ListAPIView):
#     queryset = Product.objects.all()
#     serializer_class = ProductSerializer

#     def get_queryset(self, *args, **kwargs):
#         qs = super().get_queryset(*args, **kwargs)
#         q = self.request.GET.get("q")
#         # user = None
#         if q is None:
#             return Product.objects.none()
#         # if self.request.user.is_authenticated:
#         #     user = self.request.user
#         # results = qs.search(q, user=user)
#         results = qs.search(q)
#         return results


class SearchListView(generics.GenericAPIView):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]

    def get(self, request, *args, **kwargs):
        user = None
        if request.user.is_authenticated:
            user = request.user
        query = request.GET.get("q")
        # public = str(request.GET.get("public")) != "0"
        categories = request.GET.get("category") or None
        if not query:
            return Response("", status=400)
        # results = client.perform_search(query, tags=tag, user=user, public=public)
        if user:
            # Check if the search query already exists for the user
            recent_search, created = RecentSearch.objects.get_or_create(
                user=user, query=query
            )
            if not created:
                # If the query already exists, update the timestamp
                recent_search.timestamp = timezone.now()
                recent_search.save()

        results = client.perform_search(query, category=categories)
        return Response(results)


class BulkStoreRecentSearchView(generics.CreateAPIView):
    serializer_class = BulkStoreRecentSearchSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        searches = serializer.validated_data["searches"]
        response_data = {"stored": [], "errors": []}

        for search in searches:
            query = search["query"]

            try:
                # Check if the search already exists for the user
                recent_search, created = RecentSearch.objects.update_or_create(
                    user=request.user, query=query, defaults={"query": query}
                )

                if created:
                    response_data["stored"].append(
                        {"query": query, "status": "created"}
                    )
                else:
                    response_data["stored"].append(
                        {"query": query, "status": "updated"}
                    )
            except Exception as e:
                response_data["errors"].append({"query": query, "detail": str(e)})

        return Response(response_data, status=status.HTTP_200_OK)


class StoreRecentSearchView(generics.CreateAPIView):
    serializer_class = RecentSearchSerializer

    def post(self, request, *args, **kwargs):
        query = request.data.get("query")
        if not query:
            return Response(
                {"detail": "No search query provided."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Create or update recent search
        recent_search = RecentSearch.objects.create(user=request.user, query=query)

        return Response(
            RecentSearchSerializer(recent_search).data, status=status.HTTP_201_CREATED
        )


class RecentSearchListView(generics.ListAPIView):
    serializer_class = RecentSearchSerializer

    def get_queryset(self):
        return RecentSearch.objects.filter(user=self.request.user).order_by(
            "-timestamp"
        )
