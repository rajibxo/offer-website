from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path

from offers import views


urlpatterns = [
    path("health/", views.health_check, name="health_check"),
    path("admin/", admin.site.urls),
    path("api/home/", views.home_data, name="home_data"),
    path("api/offers/", views.offer_list, name="offer_list"),
    path("api/products/<int:product_id>/", views.product_detail, name="product_detail"),
    path("api/sellers/<int:seller_id>/dashboard/", views.seller_dashboard, name="seller_dashboard"),
    path("api/sellers/login/", views.seller_login, name="seller_login"),
    path("api/sellers/register/", views.seller_register, name="seller_register"),
    path("api/sellers/<int:seller_id>/status/", views.seller_status, name="seller_status"),
    path("api/sellers/<int:seller_id>/offers/", views.seller_offer_create, name="seller_offer_create"),
    path("api/sellers/<int:seller_id>/offers/<int:offer_id>/", views.seller_offer_update, name="seller_offer_update"),
    path("api/sellers/<int:seller_id>/offers/<int:offer_id>/delete/", views.seller_offer_delete, name="seller_offer_delete"),
    path("api/sellers/<int:seller_id>/offers/upload-csv/", views.seller_csv_upload, name="seller_csv_upload"),
]

from django.views.static import serve

urlpatterns += [
    path("media/<path:path>", serve, {"document_root": settings.MEDIA_ROOT}),
]
