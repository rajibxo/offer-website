from django.db import models


SELLER_STATUSES = [
    ("pending", "Pending review"),
    ("active", "Active"),
    ("frozen", "Pending review / Frozen"),
    ("rejected", "Rejected"),
]


class Category(models.Model):
    name = models.CharField(max_length=80, unique=True)

    def __str__(self):
        return self.name


class SubCategory(models.Model):
    category = models.ForeignKey(Category, related_name="subcategories", on_delete=models.CASCADE)
    name = models.CharField(max_length=80)

    class Meta:
        unique_together = ("category", "name")

    def __str__(self):
        return f"{self.category.name} / {self.name}"


class Seller(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField(blank=True, default="")
    login_code = models.CharField(max_length=80, default="seller123")
    city = models.CharField(max_length=80)
    latitude = models.FloatField(default=0)
    longitude = models.FloatField(default=0)
    status = models.CharField(max_length=20, choices=SELLER_STATUSES, default="pending")
    trust_score = models.PositiveSmallIntegerField(default=50)
    verified_badge = models.BooleanField(default=False)
    review_notes = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField(max_length=140)
    brand = models.CharField(max_length=80)
    category = models.ForeignKey(Category, on_delete=models.PROTECT)
    subcategory = models.ForeignKey(SubCategory, on_delete=models.PROTECT)
    description = models.TextField()
    image_url = models.URLField(blank=True)

    def __str__(self):
        return f"{self.brand} {self.name}"


class Offer(models.Model):
    product = models.ForeignKey(Product, related_name="offers", on_delete=models.CASCADE)
    seller = models.ForeignKey(Seller, related_name="offers", on_delete=models.CASCADE)
    original_price = models.DecimalField(max_digits=10, decimal_places=2)
    offer_price = models.DecimalField(max_digits=10, decimal_places=2)
    discount_percent = models.PositiveSmallIntegerField()
    city = models.CharField(max_length=80)
    event_name = models.CharField(max_length=80, blank=True)
    sales_count = models.PositiveIntegerField(default=0)
    views_count = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ["offer_price"]

    def __str__(self):
        return f"{self.product.name} from {self.seller.name}"


class Review(models.Model):
    seller = models.ForeignKey(Seller, related_name="reviews", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, related_name="reviews", null=True, blank=True, on_delete=models.SET_NULL)
    user_name = models.CharField(max_length=80)
    rating = models.PositiveSmallIntegerField()
    comment = models.TextField()
    misleading_price_flag = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.rating}/5 by {self.user_name}"


class Advertisement(models.Model):
    title = models.CharField(max_length=120)
    subtitle = models.CharField(max_length=180)
    image_url = models.URLField()
    destination_url = models.URLField(blank=True)
    sort_order = models.PositiveSmallIntegerField(default=0)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ["sort_order", "title"]

    def __str__(self):
        return self.title


class SiteConfiguration(models.Model):
    site_name = models.CharField(max_length=120, default="OfferKi")
    tagline = models.CharField(max_length=160, default="Local deals marketplace")
    logo = models.FileField(upload_to="site/", blank=True)

    def __str__(self):
        return self.site_name
