from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class UnknownBoolean(models.IntegerChoices):
    UNKNOWN = 0, "Unknown"
    NO = 1, "No"
    YES = 2, "Yes"


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Cafe(TimeStampedModel):
    osm_id = models.PositiveBigIntegerField(unique=True)
    osm_type = models.CharField(max_length=10)
    name = models.CharField(max_length=200, blank=True)
    latitude = models.FloatField(validators=[MinValueValidator(-90), MaxValueValidator(90)])
    longitude = models.FloatField(validators=[MinValueValidator(-180), MaxValueValidator(180)])
    address = models.CharField(max_length=300, blank=True)
    postcode = models.CharField(max_length=20, blank=True)
    city = models.CharField(max_length=100, blank=True, default="Vienna")
    website = models.URLField(blank=True)
    phone = models.CharField(max_length=50, blank=True)
    opening_hours = models.CharField(max_length=500, blank=True)
    wheelchair = models.PositiveSmallIntegerField(
        choices=UnknownBoolean.choices, default=UnknownBoolean.UNKNOWN
    )
    outdoor_seating = models.PositiveSmallIntegerField(
        choices=UnknownBoolean.choices, default=UnknownBoolean.UNKNOWN
    )
    wifi = models.PositiveSmallIntegerField(
        choices=UnknownBoolean.choices, default=UnknownBoolean.UNKNOWN
    )
    sockets = models.PositiveSmallIntegerField(
        choices=UnknownBoolean.choices, default=UnknownBoolean.UNKNOWN
    )
    quietness = models.PositiveSmallIntegerField(
        choices=UnknownBoolean.choices, default=UnknownBoolean.UNKNOWN
    )
    comfort = models.PositiveSmallIntegerField(
        choices=UnknownBoolean.choices, default=UnknownBoolean.UNKNOWN
    )
    price_level = models.PositiveSmallIntegerField(
        choices=((0, "Unknown"), (1, "1"), (2, "2"), (3, "3"), (4, "4")),
        default=0,
    )
    is_hidden = models.BooleanField(default=False)
    is_suggested = models.BooleanField(default=False)
    is_approved = models.BooleanField(default=True)
    last_confirmed = models.DateTimeField(null=True, blank=True)
    locally_edited_fields = models.JSONField(default=list, blank=True)

    class Meta:
        ordering = ("name", "osm_id")

    def __str__(self):
        return self.name or f"Cafe OSM {self.osm_id}"


class Rating(TimeStampedModel):
    cafe = models.ForeignKey(Cafe, on_delete=models.CASCADE, related_name="ratings")
    nickname = models.CharField(max_length=40)
    wifi = models.DecimalField(
        max_digits=3, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(1)],
    )
    sockets = models.DecimalField(
        max_digits=3, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(1)],
    )
    quietness = models.DecimalField(
        max_digits=3, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(1)],
    )
    comfort = models.DecimalField(
        max_digits=3, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(1)],
    )
    visit_date = models.DateField(null=True, blank=True)
    is_hidden = models.BooleanField(default=False)


class Comment(TimeStampedModel):
    cafe = models.ForeignKey(Cafe, on_delete=models.CASCADE, related_name="comments")
    nickname = models.CharField(max_length=40)
    body = models.TextField(max_length=3000)
    is_hidden = models.BooleanField(default=False)
    held_for_review = models.BooleanField(default=False)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self):
        return f"{self.nickname}: {self.body[:50]}"


class Source(TimeStampedModel):
    cafe = models.ForeignKey(Cafe, on_delete=models.CASCADE, related_name="sources")
    title = models.CharField(max_length=300)
    author = models.CharField(max_length=200, blank=True)
    link = models.URLField()
    source_published_at = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ("-source_published_at", "-created_at")

    def __str__(self):
        return self.title


class Report(TimeStampedModel):
    class Reason(models.TextChoices):
        INCORRECT = "incorrect", "Incorrect"
        OUTDATED = "outdated", "Outdated"
        SPAM = "spam", "Spam"
        ABUSIVE = "abusive", "Abusive"
        OTHER = "other", "Other"

    class Status(models.TextChoices):
        OPEN = "open", "Open"
        RESOLVED = "resolved", "Resolved"
        DISMISSED = "dismissed", "Dismissed"

    reason = models.CharField(max_length=20, choices=Reason.choices)
    details = models.TextField(max_length=2000, blank=True)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.OPEN
    )
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveBigIntegerField()
    target = GenericForeignKey("content_type", "object_id")

    class Meta:
        ordering = ("status", "-created_at")
