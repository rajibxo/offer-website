from django.contrib import admin
from django.contrib.admin import AdminSite
from django.urls import reverse
from types import MethodType

from .models import Advertisement, Category, Offer, Product, Review, Seller, SiteConfiguration, SubCategory


@admin.register(Advertisement)
class AdvertisementAdmin(admin.ModelAdmin):
    list_display = ("title", "sort_order", "active", "destination_url")
    list_editable = ("sort_order", "active")
    search_fields = ("title", "subtitle")


admin.site.register(Category)
admin.site.register(Offer)
admin.site.register(Product)
admin.site.register(Review)
admin.site.register(Seller)
admin.site.register(SiteConfiguration)
admin.site.register(SubCategory)

admin.site.site_header = "OfferKi administration"
admin.site.site_title = "OfferKi admin"
admin.site.index_title = "Marketplace control center"
admin.site.index_template = "admin/index.html"


def offerki_admin_index(self, request, extra_context=None):
    metrics = [
        {"label": "Products", "value": Product.objects.count(), "url": reverse("admin:offers_product_changelist"), "tone": "orange"},
        {"label": "Offers", "value": Offer.objects.count(), "url": reverse("admin:offers_offer_changelist"), "tone": "navy"},
        {"label": "Vendors", "value": Seller.objects.count(), "url": reverse("admin:offers_seller_changelist"), "tone": "teal"},
        {
            "label": "Pending review",
            "value": Seller.objects.filter(status="pending").count(),
            "url": f'{reverse("admin:offers_seller_changelist")}?status__exact=pending',
            "tone": "coral",
        },
    ]
    context = {"offerki_metrics": metrics, **(extra_context or {})}
    return AdminSite.index(self, request, context)


admin.site.index = MethodType(offerki_admin_index, admin.site)
