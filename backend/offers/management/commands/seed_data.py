from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from offers.models import Advertisement, Category, Offer, Product, Review, Seller, SiteConfiguration, SubCategory


class Command(BaseCommand):
    help = "Seed the local database with marketplace demo data."

    def handle(self, *args, **options):
        Review.objects.all().delete()
        Offer.objects.all().delete()
        Product.objects.all().delete()
        Seller.objects.all().delete()
        SubCategory.objects.all().delete()
        Category.objects.all().delete()
        Advertisement.objects.all().delete()
        SiteConfiguration.objects.all().delete()

        user_model = get_user_model()
        admin_user, _ = user_model.objects.get_or_create(username="admin", defaults={"is_staff": True, "is_superuser": True})
        admin_user.is_staff = True
        admin_user.is_superuser = True
        admin_user.set_password("admin12345")
        admin_user.save()

        electronics = Category.objects.create(name="Electronics")
        fashion = Category.objects.create(name="Fashion")
        home = Category.objects.create(name="Home")

        phones = SubCategory.objects.create(category=electronics, name="Phones")
        laptops = SubCategory.objects.create(category=electronics, name="Laptops")
        shoes = SubCategory.objects.create(category=fashion, name="Shoes")
        decor = SubCategory.objects.create(category=home, name="Decor")

        sellers = [
            Seller.objects.create(name="Nanjing Digital Hub", email="nanjing@example.com", login_code="seller123", city="Nanjing", latitude=32.0603, longitude=118.7969, status="active", trust_score=92, verified_badge=True, review_notes="Manual verification completed."),
            Seller.objects.create(name="Shanghai Value Store", email="shanghai@example.com", login_code="seller123", city="Shanghai", latitude=31.2304, longitude=121.4737, status="active", trust_score=86, verified_badge=True, review_notes="Trusted badge issued after document check."),
            Seller.objects.create(name="Hangzhou Outlet", email="hangzhou@example.com", login_code="seller123", city="Hangzhou", latitude=30.2741, longitude=120.1551, status="pending", trust_score=64, verified_badge=False, review_notes="Waiting for address verification."),
            Seller.objects.create(name="Suzhou Everyday Deals", email="suzhou@example.com", login_code="seller123", city="Suzhou", latitude=31.2989, longitude=120.5853, status="frozen", trust_score=58, verified_badge=False, review_notes="Temporarily frozen after misleading discount flags."),
        ]

        SiteConfiguration.objects.create(site_name="OfferKi", tagline="Local deals marketplace", logo="site/ok.png")

        phone = Product.objects.create(name="Nova X Phone", brand="NovaTech", category=electronics, subcategory=phones, description="High refresh display, long battery life, and dual camera.", image_url="https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?auto=format&fit=crop&w=900&q=80")
        laptop = Product.objects.create(name="AirLite 14 Laptop", brand="CloudBook", category=electronics, subcategory=laptops, description="Lightweight laptop for office work, study, and travel.", image_url="https://images.unsplash.com/photo-1496181133206-80ce9b88a853?auto=format&fit=crop&w=900&q=80")
        sneakers = Product.objects.create(name="StreetFlex Sneakers", brand="UrbanRun", category=fashion, subcategory=shoes, description="Comfort sneakers with breathable fabric and everyday styling.", image_url="https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=900&q=80")
        lamp = Product.objects.create(name="Moon Table Lamp", brand="CasaRay", category=home, subcategory=decor, description="Warm LED lamp for desks, bedrooms, and small apartments.", image_url="https://images.unsplash.com/photo-1507473885765-e6ed057f782c?auto=format&fit=crop&w=900&q=80")

        Offer.objects.bulk_create(
            [
                Offer(product=phone, seller=sellers[0], original_price=Decimal("3999.00"), offer_price=Decimal("3299.00"), discount_percent=18, city="Nanjing", event_name="七夕", sales_count=218, views_count=3100),
                Offer(product=phone, seller=sellers[1], original_price=Decimal("3999.00"), offer_price=Decimal("3199.00"), discount_percent=20, city="Shanghai", event_name="New Year", sales_count=172, views_count=2870),
                Offer(product=phone, seller=sellers[2], original_price=Decimal("3999.00"), offer_price=Decimal("3499.00"), discount_percent=13, city="Hangzhou", event_name="", sales_count=39, views_count=760),
                Offer(product=laptop, seller=sellers[0], original_price=Decimal("6299.00"), offer_price=Decimal("5599.00"), discount_percent=11, city="Nanjing", event_name="Ramadan", sales_count=96, views_count=1800),
                Offer(product=laptop, seller=sellers[1], original_price=Decimal("6299.00"), offer_price=Decimal("5399.00"), discount_percent=14, city="Shanghai", event_name="", sales_count=120, views_count=2100),
                Offer(product=sneakers, seller=sellers[2], original_price=Decimal("699.00"), offer_price=Decimal("459.00"), discount_percent=34, city="Hangzhou", event_name="Eid", sales_count=310, views_count=4100),
                Offer(product=sneakers, seller=sellers[3], original_price=Decimal("699.00"), offer_price=Decimal("429.00"), discount_percent=39, city="Suzhou", event_name="Valentines Day", sales_count=42, views_count=900),
                Offer(product=lamp, seller=sellers[0], original_price=Decimal("299.00"), offer_price=Decimal("199.00"), discount_percent=33, city="Nanjing", event_name="", sales_count=185, views_count=2300),
            ]
        )

        Advertisement.objects.bulk_create(
            [
                Advertisement(title="七夕 gift picks", subtitle="Own-platform featured offers for couples and friends.", image_url="https://images.unsplash.com/photo-1512909006721-3d6018887383?auto=format&fit=crop&w=1000&q=80", destination_url="https://example.com/qixi-offers", sort_order=1),
                Advertisement(title="Verified seller week", subtitle="Shop trusted badge sellers with higher confidence.", image_url="https://images.unsplash.com/photo-1556742049-0cfed4f6a45d?auto=format&fit=crop&w=1000&q=80", destination_url="https://example.com/verified-sellers", sort_order=2),
                Advertisement(title="Local deals nearby", subtitle="Nearest city deals are prioritized in best offers.", image_url="https://images.unsplash.com/photo-1517245386807-bb43f82c33c4?auto=format&fit=crop&w=1000&q=80", destination_url="https://example.com/local-deals", sort_order=3),
            ]
        )

        Review.objects.bulk_create(
            [
                Review(seller=sellers[0], product=phone, user_name="Mina", rating=5, comment="Price matched the checkout amount and delivery was quick."),
                Review(seller=sellers[1], product=laptop, user_name="Alex", rating=4, comment="Good discount and clear warranty notes."),
                Review(seller=sellers[3], product=sneakers, user_name="Chen", rating=2, comment="Discount looked higher than the market price difference.", misleading_price_flag=True),
            ]
        )

        self.stdout.write(self.style.SUCCESS("Seed data created. Admin login: admin / admin12345. Seller login: nanjing@example.com / seller123"))
