from django.db import models


class MenuItem(models.Model):
    CATEGORIES = [
        ("starter", "Starters"), ("main", "Main course"), ("rice", "Rice & breads"),
        ("dessert", "Desserts"), ("drink", "Drinks"),
    ]
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=10, choices=CATEGORIES)
    description = models.CharField(max_length=200, blank=True)
    is_veg = models.BooleanField(default=True)
    available = models.BooleanField(default=True)
    emoji = models.CharField(max_length=4, default="🍽️", help_text="Shown when no photo is uploaded")
    image = models.ImageField(upload_to="dishes/", blank=True)

    class Meta:
        ordering = ["category", "name"]

    def __str__(self):
        return self.name


class Package(models.Model):
    name = models.CharField(max_length=80)
    tagline = models.CharField(max_length=160, blank=True)
    price_per_head = models.PositiveIntegerField(help_text="Rupees per guest")
    min_guests = models.PositiveIntegerField(default=20)
    items = models.ManyToManyField(MenuItem, blank=True)

    class Meta:
        ordering = ["price_per_head"]

    def __str__(self):
        return f"{self.name} (₹{self.price_per_head}/head)"


class Booking(models.Model):
    EVENTS = [("wedding", "Wedding"), ("birthday", "Birthday"), ("corporate", "Corporate event"),
              ("house", "House function"), ("other", "Other")]
    STATUS = [("new", "New"), ("confirmed", "Confirmed"), ("cancelled", "Cancelled")]
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    event_type = models.CharField(max_length=10, choices=EVENTS)
    event_date = models.DateField()
    guests = models.PositiveIntegerField()
    package = models.ForeignKey(Package, on_delete=models.SET_NULL, null=True, blank=True)
    message = models.TextField(blank=True)
    estimate = models.PositiveIntegerField(default=0, editable=False)
    status = models.CharField(max_length=10, choices=STATUS, default="new")
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]

    def save(self, *args, **kwargs):
        self.estimate = self.guests * self.package.price_per_head if self.package else 0
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} - {self.event_date}"


class Review(models.Model):
    name = models.CharField(max_length=80)
    event_type = models.CharField(max_length=10, choices=Booking.EVENTS, blank=True)
    rating = models.PositiveSmallIntegerField(choices=[(i, i) for i in range(5, 0, -1)])
    comment = models.TextField(max_length=600)
    approved = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]

    def __str__(self):
        return f"{self.name} ({self.rating} stars)"