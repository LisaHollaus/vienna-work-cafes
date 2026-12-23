from unittest.mock import patch

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase

from cafes.management.commands.import_vienna_cafes import cafe_values
from cafes.models import Cafe, UnknownBoolean


class CafeModelTests(TestCase):
    def test_unknown_is_a_distinct_cafe_feature_value(self):
        cafe = Cafe.objects.create(
            osm_id=100,
            osm_type="node",
            name="Test Cafe",
            latitude=48.2,
            longitude=16.3,
        )

        self.assertEqual(cafe.wifi, UnknownBoolean.UNKNOWN)
        self.assertNotEqual(cafe.wifi, UnknownBoolean.NO)


class ViennaCafeImportTests(TestCase):
    def test_import_creates_named_and_unnamed_cafes_with_coordinates(self):
        elements = [
            {
                "type": "node",
                "id": 101,
                "lat": 48.2082,
                "lon": 16.3738,
                "tags": {
                    "amenity": "cafe",
                    "name": "Named Cafe",
                    "addr:street": "Testgasse",
                    "addr:housenumber": "12",
                },
            },
            {
                "type": "way",
                "id": 102,
                "center": {"lat": 48.21, "lon": 16.38},
                "tags": {"amenity": "cafe"},
            },
        ]

        with patch(
            "cafes.management.commands.import_vienna_cafes.Command.fetch_elements",
            return_value=elements,
        ):
            call_command("import_vienna_cafes", verbosity=0)

        self.assertEqual(Cafe.objects.count(), 2)
        named = Cafe.objects.get(osm_id=101)
        unnamed = Cafe.objects.get(osm_id=102)
        self.assertEqual(named.name, "Named Cafe")
        self.assertEqual(named.address, "Testgasse 12")
        self.assertEqual(unnamed.name, "")
        self.assertIsNotNone(named.last_confirmed)

    def test_import_does_not_overwrite_locally_edited_fields(self):
        cafe = Cafe.objects.create(
            osm_id=103,
            osm_type="node",
            name="My corrected name",
            latitude=48.2,
            longitude=16.3,
            locally_edited_fields=["name", "address", "latitude", "longitude"],
        )
        elements = [{
            "type": "node",
            "id": 103,
            "lat": 48.25,
            "lon": 16.35,
            "tags": {
                "amenity": "cafe",
                "name": "OSM name",
                "addr:street": "OSM street",
            },
        }]

        with patch(
            "cafes.management.commands.import_vienna_cafes.Command.fetch_elements",
            return_value=elements,
        ):
            call_command("import_vienna_cafes", verbosity=0)

        cafe.refresh_from_db()
        self.assertEqual(cafe.name, "My corrected name")
        self.assertNotEqual(cafe.latitude, 48.25)
        self.assertEqual(cafe.latitude, 48.2)

    def test_empty_import_returns_an_error_and_keeps_existing_data(self):
        Cafe.objects.create(
            osm_id=104,
            osm_type="node",
            name="Existing Cafe",
            latitude=48.2,
            longitude=16.3,
        )

        with patch(
            "cafes.management.commands.import_vienna_cafes.Command.fetch_elements",
            return_value=[],
        ):
            with self.assertRaises(CommandError):
                call_command("import_vienna_cafes", verbosity=0)

        self.assertTrue(Cafe.objects.filter(osm_id=104).exists())