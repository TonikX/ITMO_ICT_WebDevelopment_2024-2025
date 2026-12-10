from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Profession, Skill, Warrior


class WarriorsPracticeTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(
            username="warriors-test", password="test-password-123"
        )
        self.client = APIClient()
        self.client.force_authenticate(user)
        self.profession = Profession.objects.create(title="Pilot")
        self.skill = Skill.objects.create(title="Navigation")

    def test_warrior_nested_reads_and_relationship_writes(self):
        created = self.client.post(
            "/api/warriors/",
            {
                "name": "Astra",
                "race": "human",
                "level": 3,
                "profession_id": self.profession.id,
                "skill_ids": [self.skill.id],
            },
            format="json",
        )
        self.assertEqual(created.status_code, 201, created.data)
        warrior_id = created.data["id"]

        detail = self.client.get(f"/api/warriors/{warrior_id}/")
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.data["profession"]["title"], "Pilot")
        self.assertEqual(detail.data["warrior_skills"][0]["skill"]["title"], "Navigation")

        updated = self.client.patch(
            f"/api/warriors/{warrior_id}/",
            {"level": 4, "skill_ids": []},
            format="json",
        )
        self.assertEqual(updated.status_code, 200, updated.data)
        self.assertEqual(updated.data["level"], 4)

        removed = self.client.delete(f"/api/warriors/{warrior_id}/")
        self.assertEqual(removed.status_code, 204)
        self.assertFalse(Warrior.objects.filter(pk=warrior_id).exists())

    def test_skill_endpoint_creates_and_uses_404_for_missing_skill(self):
        created = self.client.post("/api/skills/", {"title": "First aid"}, format="json")
        self.assertEqual(created.status_code, 201, created.data)
        missing = self.client.get("/api/skills/999999/")
        self.assertEqual(missing.status_code, 404)
