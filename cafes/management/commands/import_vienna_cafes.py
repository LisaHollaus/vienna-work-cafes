import json
import time
import urllib.parse
import urllib.error
import urllib.request

from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from cafes.models import Cafe


OVERPASS_URL = "https://overpass-api.de/api/interpreter"
VIENNA_BOUNDS = "48.1180,16.1818,48.3227,16.5775"
OSM_FIELDS = (
    "name",
    "latitude",
    "longitude",
    "address",
    "postcode",
    "city",
    "website",
    "phone",
    "opening_hours",
)


def element_coordinates(element):
    if element.get("type") == "node":
        latitude = element.get("lat")
        longitude = element.get("lon")
    else:
        center = element.get("center") or {}
        latitude = center.get("lat")
        longitude = center.get("lon")
    if latitude is None or longitude is None:
        return None
    return float(latitude), float(longitude)


def cafe_values(element):
    tags = element.get("tags") or {}
    coordinates = element_coordinates(element)
    if not coordinates:
        return None
    latitude, longitude = coordinates
    street = " ".join(
        part for part in (tags.get("addr:street"), tags.get("addr:housenumber")) if part
    )
    address = tags.get("addr:full") or street
    return {
        "osm_type": element["type"],
        "name": tags.get("name", ""),
        "latitude": latitude,
        "longitude": longitude,
        "address": address,
        "postcode": tags.get("addr:postcode", ""),
        "city": tags.get("addr:city", "Vienna"),
        "website": tags.get("website") or tags.get("contact:website") or "",
        "phone": tags.get("phone") or tags.get("contact:phone") or "",
        "opening_hours": tags.get("opening_hours", ""),
    }


class Command(BaseCommand):
    help = "Import cafes in Vienna from the Overpass API."

    def add_arguments(self, parser):
        parser.add_argument(
            "--url",
            default=OVERPASS_URL,
            help="Override the Overpass endpoint.",
        )
        parser.add_argument("--timeout", type=float, default=30)
        parser.add_argument("--retries", type=int, default=3)

    def fetch_elements(self, url, timeout, retries):
        query = f"""
        [out:json][timeout:{int(timeout)}];
        (
          nwr["amenity"="cafe"]({VIENNA_BOUNDS});
        );
        out tags center;
        """
        data = urllib.parse.urlencode({"data": query}).encode("utf-8")

        for attempt in range(retries):
            request = urllib.request.Request(
                url,
                data=data,
                headers={
                    "Content-Type": "application/x-www-form-urlencoded",
                    "User-Agent": "Vienna Work Cafes/1.0 (local OSM import)",
                },
                method="POST",
            )
            try:
                with urllib.request.urlopen(request, timeout=timeout) as response:
                    payload = json.loads(response.read().decode("utf-8"))
                elements = payload.get("elements")
                if not isinstance(elements, list):
                    raise ValueError("Overpass response has no element list")
                return elements
            except (OSError, urllib.error.URLError, json.JSONDecodeError, ValueError) as exc:
                if attempt == retries - 1:
                    raise CommandError(
                        f"Overpass import failed after {retries} attempts: {exc}"
                    ) from exc
                delay = 2 ** attempt
                self.stderr.write(
                    self.style.WARNING(
                        f"Overpass request failed; retrying in {delay} seconds."
                    )
                )
                time.sleep(delay)

        raise CommandError("Overpass import failed.")

    def handle(self, *args, **options):
        elements = self.fetch_elements(
            options["url"], options["timeout"], options["retries"]
        )
        if not elements:
            raise CommandError("Overpass returned no cafes; existing data was kept.")

        created = 0
        updated = 0
        skipped = 0
        confirmed_at = timezone.now()

        for element in elements:
            osm_id = element.get("id")
            values = cafe_values(element)
            if not osm_id or not values:
                skipped += 1
                continue

            cafe, was_created = Cafe.objects.get_or_create(
                osm_id=osm_id,
                defaults=values,
            )
            locally_edited = set(cafe.locally_edited_fields)
            for field, value in values.items():
                if field not in locally_edited:
                    setattr(cafe, field, value)
            cafe.last_confirmed = confirmed_at
            cafe.save()

            if was_created:
                created += 1
            else:
                updated += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Import complete: {created} created, {updated} updated, "
                f"{skipped} skipped."
            )
        )
