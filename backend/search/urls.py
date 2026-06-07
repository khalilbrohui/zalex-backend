from django.urls import path

from . import views

urlpatterns = [
    path("", views.SearchListView.as_view(), name="search"),
    path(
        "store/",
        views.StoreRecentSearchView.as_view(),
        name="store-recent-search",
    ),
    path("store/bulk/", views.BulkStoreRecentSearchView.as_view(), name="bulk-store-recent-search"),
    path("recent/", views.RecentSearchListView.as_view(), name="recent-searches"),
]
