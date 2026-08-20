import csv
import io
import json
from decimal import Decimal, InvalidOperation
from math import asin, cos, radians, sin, sqrt

from django.db import connection
from django.db.models import Min, Q
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .models import Advertisement, Category, Offer, Product, Seller, SiteConfiguration


@require_http_methods(["GET"])
def health_check(request):
    connection.ensure_connection()
    return JsonResponse({"status": "ok"})


def seller_to_dict(seller):
    reviews = list(seller.reviews.all()[:5])
    average_rating = round(sum(review.rating for review in reviews) / len(reviews), 1) if reviews else None
    return {
        "id": seller.id,
        "name": seller.name,
        "city": seller.city,
        "status": seller.status,
        "trustScore": seller.trust_score,
        "verifiedBadge": seller.verified_badge,
        "averageRating": average_rating,
        "reviewNotes": seller.review_notes,
        "reviews": [
            {
                "userName": review.user_name,
                "rating": review.rating,
                "comment": review.comment,
                "misleadingPriceFlag": review.misleading_price_flag,
            }
            for review in reviews
        ],
    }


def seller_token(seller):
    return f"seller-{seller.id}-{seller.login_code}"


def site_configuration_to_dict(request):
    config = SiteConfiguration.objects.first()

    if not config:
        return {"siteName": "OfferKi", "tagline": "Local deals marketplace", "logoUrl": ""}

    logo_url = request.build_absolute_uri(config.logo.url) if config.logo else ""
    return {"siteName": config.site_name, "tagline": config.tagline, "logoUrl": logo_url}


def offer_to_dict(offer, user_latitude=None, user_longitude=None):
    data = {
        "id": offer.id,
        "productId": offer.product_id,
        "productName": offer.product.name,
        "brand": offer.product.brand,
        "category": offer.product.category.name,
        "subcategory": offer.product.subcategory.name,
        "description": offer.product.description,
        "imageUrl": offer.product.image_url,
        "seller": seller_to_dict(offer.seller),
        "originalPrice": float(offer.original_price),
        "offerPrice": float(offer.offer_price),
        "discountPercent": offer.discount_percent,
        "city": offer.city,
        "eventName": offer.event_name,
        "salesCount": offer.sales_count,
        "viewsCount": offer.views_count,
        "active": offer.active,
    }

    if user_latitude is not None and user_longitude is not None:
        data["distanceKm"] = round(distance_km(user_latitude, user_longitude, offer.seller.latitude, offer.seller.longitude), 1)

    return data


def distance_km(lat1, lon1, lat2, lon2):
    earth_radius_km = 6371
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    lat_delta = lat2 - lat1
    lon_delta = lon2 - lon1
    a = sin(lat_delta / 2) ** 2 + cos(lat1) * cos(lat2) * sin(lon_delta / 2) ** 2
    return earth_radius_km * 2 * asin(sqrt(a))


def parse_float(value):
    try:
        return float(value) if value not in (None, "") else None
    except ValueError:
        return None


def parse_decimal(value):
    try:
        return Decimal(str(value)) if value not in (None, "") else None
    except (InvalidOperation, ValueError):
        return None


def parse_bool(value, default=True):
    if value in (None, ""):
        return default
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"1", "true", "yes", "y", "published", "active"}


def require_seller_token(request, seller):
    return request.headers.get("X-Seller-Token") == seller_token(seller)


def get_or_create_category_pair(category_name, subcategory_name):
    category_name = (category_name or "General").strip() or "General"
    subcategory_name = (subcategory_name or "Other").strip() or "Other"
    category, _ = Category.objects.get_or_create(name=category_name)
    subcategory, _ = category.subcategories.get_or_create(name=subcategory_name)
    return category, subcategory


def create_seller_listing(seller, payload):
    category, subcategory = get_or_create_category_pair(payload.get("category"), payload.get("subcategory"))
    original_price = parse_decimal(payload.get("originalPrice") or payload.get("original_price"))
    offer_price = parse_decimal(payload.get("offerPrice") or payload.get("offer_price"))
    discount_percent = payload.get("discountPercent", payload.get("discount_percent", 0))

    if original_price is None or offer_price is None:
        raise ValueError("Original price and offer price are required.")

    try:
        discount_percent = max(0, min(100, int(discount_percent or 0)))
    except ValueError as exc:
        raise ValueError("Discount percent must be a number.") from exc

    product = Product.objects.create(
        name=(payload.get("productName") or payload.get("product_name") or "").strip(),
        brand=(payload.get("brand") or "").strip(),
        category=category,
        subcategory=subcategory,
        description=(payload.get("description") or "").strip(),
        image_url=(payload.get("imageUrl") or payload.get("image_url") or "").strip(),
    )

    if not product.name or not product.brand:
        product.delete()
        raise ValueError("Product name and brand are required.")

    offer = Offer.objects.create(
        product=product,
        seller=seller,
        original_price=original_price,
        offer_price=offer_price,
        discount_percent=discount_percent,
        city=(payload.get("city") or seller.city).strip() or seller.city,
        event_name=(payload.get("eventName") or payload.get("event_name") or "").strip(),
        active=parse_bool(payload.get("active"), True),
    )
    return offer


def filtered_offers(request):
    offers = Offer.objects.select_related("product", "seller", "product__category", "product__subcategory").filter(active=True)
    search = request.GET.get("search", "").strip()
    category = request.GET.get("category", "").strip()
    subcategory = request.GET.get("subcategory", "").strip()
    brand = request.GET.get("brand", "").strip()
    city = request.GET.get("city", "").strip()
    event = request.GET.get("event", "").strip()
    min_discount = parse_float(request.GET.get("minDiscount"))
    max_price = parse_float(request.GET.get("maxPrice"))

    if search:
        offers = offers.filter(
            Q(product__name__icontains=search)
            | Q(product__brand__icontains=search)
            | Q(product__description__icontains=search)
            | Q(seller__name__icontains=search)
        )
    if category:
        offers = offers.filter(product__category__name__iexact=category)
    if subcategory:
        offers = offers.filter(product__subcategory__name__iexact=subcategory)
    if brand:
        offers = offers.filter(product__brand__icontains=brand)
    if city:
        offers = offers.filter(city__iexact=city)
    if event:
        offers = offers.filter(event_name__iexact=event)
    if min_discount is not None:
        offers = offers.filter(discount_percent__gte=min_discount)
    if max_price is not None:
        offers = offers.filter(offer_price__lte=max_price)

    return offers


@require_http_methods(["GET"])
def home_data(request):
    user_latitude = parse_float(request.GET.get("lat"))
    user_longitude = parse_float(request.GET.get("lng"))
    offers = list(filtered_offers(request))
    categories = Category.objects.prefetch_related("subcategories").all()
    best_price_by_product = Offer.objects.values("product_id").annotate(best_price=Min("offer_price"))
    best_pairs = {(row["product_id"], row["best_price"]) for row in best_price_by_product}
    best_deals = [offer for offer in offers if (offer.product_id, offer.offer_price) in best_pairs]

    if user_latitude is not None and user_longitude is not None:
        best_deals.sort(key=lambda offer: distance_km(user_latitude, user_longitude, offer.seller.latitude, offer.seller.longitude))

    event_deals = [offer for offer in offers if offer.event_name]

    return JsonResponse(
        {
            "siteConfiguration": site_configuration_to_dict(request),
            "advertisements": [
                {
                    "id": ad.id,
                    "title": ad.title,
                    "subtitle": ad.subtitle,
                    "imageUrl": ad.image_url,
                    "destinationUrl": ad.destination_url,
                }
                for ad in Advertisement.objects.filter(active=True)
            ],
            "categories": [
                {
                    "id": category.id,
                    "name": category.name,
                    "subcategories": [{"id": sub.id, "name": sub.name} for sub in category.subcategories.all()],
                }
                for category in categories
            ],
            "bestDeals": [offer_to_dict(offer, user_latitude, user_longitude) for offer in best_deals[:6]],
            "eventDeals": [offer_to_dict(offer, user_latitude, user_longitude) for offer in event_deals[:6]],
            "offers": [offer_to_dict(offer, user_latitude, user_longitude) for offer in offers],
        }
    )


@require_http_methods(["GET"])
def offer_list(request):
    user_latitude = parse_float(request.GET.get("lat"))
    user_longitude = parse_float(request.GET.get("lng"))
    offers = list(filtered_offers(request))

    if user_latitude is not None and user_longitude is not None:
        offers.sort(key=lambda offer: distance_km(user_latitude, user_longitude, offer.seller.latitude, offer.seller.longitude))

    return JsonResponse({"offers": [offer_to_dict(offer, user_latitude, user_longitude) for offer in offers]})


@require_http_methods(["GET"])
def product_detail(request, product_id):
    product = Product.objects.select_related("category", "subcategory").get(id=product_id)
    offers = Offer.objects.select_related("seller", "product", "product__category", "product__subcategory").filter(product=product, active=True)
    return JsonResponse(
        {
            "product": {
                "id": product.id,
                "name": product.name,
                "brand": product.brand,
                "category": product.category.name,
                "subcategory": product.subcategory.name,
                "description": product.description,
                "imageUrl": product.image_url,
            },
            "comparisonOffers": [offer_to_dict(offer) for offer in offers],
        }
    )


def seller_dashboard_payload(seller_id):
    seller = Seller.objects.prefetch_related("reviews", "offers__product").get(id=seller_id)
    offers = list(seller.offers.select_related("product", "product__category", "product__subcategory").all())
    return {
        "seller": seller_to_dict(seller),
        "metrics": {
            "totalProducts": len({offer.product_id for offer in offers}),
            "totalOffers": len(offers),
            "totalSales": sum(offer.sales_count for offer in offers),
            "totalViews": sum(offer.views_count for offer in offers),
        },
        "offers": [offer_to_dict(offer) for offer in offers],
    }


@require_http_methods(["GET"])
def seller_dashboard(request, seller_id):
    return JsonResponse(seller_dashboard_payload(seller_id))


@csrf_exempt
@require_http_methods(["POST", "OPTIONS"])
def seller_login(request):
    payload = json.loads(request.body or "{}")
    email = payload.get("email", "").strip().lower()
    login_code = payload.get("loginCode", "").strip()

    try:
        seller = Seller.objects.get(email__iexact=email, login_code=login_code)
    except Seller.DoesNotExist:
        return JsonResponse({"error": "Invalid seller email or login code."}, status=401)

    return JsonResponse({"token": seller_token(seller), "dashboard": seller_dashboard_payload(seller.id)})


@csrf_exempt
@require_http_methods(["POST", "OPTIONS"])
def seller_register(request):
    payload = json.loads(request.body or "{}")
    email = payload.get("email", "").strip().lower()

    if not email or Seller.objects.filter(email__iexact=email).exists():
        return JsonResponse({"error": "Use a unique seller email."}, status=400)

    seller = Seller.objects.create(
        name=payload.get("name", "").strip() or "New Seller",
        email=email,
        login_code=payload.get("loginCode", "").strip() or "seller123",
        city=payload.get("city", "").strip() or "Pending city",
        status="pending",
        trust_score=50,
        verified_badge=False,
        review_notes="New seller account is pending manual review.",
    )
    return JsonResponse({"token": seller_token(seller), "dashboard": seller_dashboard_payload(seller.id)}, status=201)


@csrf_exempt
@require_http_methods(["POST", "OPTIONS"])
def seller_status(request, seller_id):
    seller = Seller.objects.get(id=seller_id)
    payload = json.loads(request.body or "{}")
    next_status = payload.get("status")

    if next_status not in {"pending", "active", "frozen", "rejected"}:
        return JsonResponse({"error": "Invalid seller status."}, status=400)

    seller.status = next_status
    seller.save(update_fields=["status"])
    return JsonResponse({"seller": seller_to_dict(seller)})


@csrf_exempt
@require_http_methods(["POST", "OPTIONS"])
def seller_offer_update(request, seller_id, offer_id):
    seller = Seller.objects.get(id=seller_id)
    if not require_seller_token(request, seller):
        return JsonResponse({"error": "Seller login is required to update this store."}, status=403)

    offer = Offer.objects.select_related("product").get(id=offer_id, seller=seller)
    payload = json.loads(request.body or "{}")
    product = offer.product

    product.name = payload.get("productName", product.name).strip() or product.name
    product.brand = payload.get("brand", product.brand).strip() or product.brand
    product.description = payload.get("description", product.description).strip() or product.description
    product.image_url = payload.get("imageUrl", product.image_url).strip()
    product.save(update_fields=["name", "brand", "description", "image_url"])

    original_price = parse_decimal(payload.get("originalPrice"))
    offer_price = parse_decimal(payload.get("offerPrice"))
    discount_percent = payload.get("discountPercent")

    if original_price is not None:
        offer.original_price = original_price
    if offer_price is not None:
        offer.offer_price = offer_price
    if discount_percent not in (None, ""):
        try:
            offer.discount_percent = max(0, min(100, int(discount_percent)))
        except ValueError:
            return JsonResponse({"error": "Discount percent must be a number."}, status=400)

    offer.city = payload.get("city", offer.city).strip() or offer.city
    offer.event_name = payload.get("eventName", offer.event_name).strip()
    offer.active = bool(payload.get("active", offer.active))
    offer.save(update_fields=["original_price", "offer_price", "discount_percent", "city", "event_name", "active"])

    return JsonResponse({"offer": offer_to_dict(offer)})


@csrf_exempt
@require_http_methods(["POST", "OPTIONS"])
def seller_offer_create(request, seller_id):
    seller = Seller.objects.get(id=seller_id)
    if not require_seller_token(request, seller):
        return JsonResponse({"error": "Seller login is required to add products."}, status=403)

    try:
        offer = create_seller_listing(seller, json.loads(request.body or "{}"))
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)

    return JsonResponse({"offer": offer_to_dict(offer), "dashboard": seller_dashboard_payload(seller.id)}, status=201)


@csrf_exempt
@require_http_methods(["POST", "OPTIONS"])
def seller_offer_delete(request, seller_id, offer_id):
    seller = Seller.objects.get(id=seller_id)
    if not require_seller_token(request, seller):
        return JsonResponse({"error": "Seller login is required to delete products."}, status=403)

    offer = Offer.objects.select_related("product").get(id=offer_id, seller=seller)
    product = offer.product
    offer.delete()

    if not product.offers.exists():
        product.delete()

    return JsonResponse({"dashboard": seller_dashboard_payload(seller.id)})


@csrf_exempt
@require_http_methods(["POST", "OPTIONS"])
def seller_csv_upload(request, seller_id):
    seller = Seller.objects.get(id=seller_id)
    if not require_seller_token(request, seller):
        return JsonResponse({"error": "Seller login is required to upload listings."}, status=403)

    upload = request.FILES.get("file")
    if not upload:
        return JsonResponse({"error": "CSV file is required."}, status=400)

    decoded_file = io.TextIOWrapper(upload.file, encoding="utf-8-sig")
    reader = csv.DictReader(decoded_file)
    created = 0
    errors = []

    for row_number, row in enumerate(reader, start=2):
        try:
            create_seller_listing(seller, row)
            created += 1
        except ValueError as exc:
            errors.append(f"Row {row_number}: {exc}")

    return JsonResponse({"created": created, "errors": errors, "dashboard": seller_dashboard_payload(seller.id)})
