from django.urls import include, path

from core.tests.backends import views

urlpatterns = [
    path("test-treeselect/", views.TestTreeselect.as_view(), name="test-treeselect"),
    path("", include("seves.urls")),
]
