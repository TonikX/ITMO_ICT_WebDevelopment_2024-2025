from rest_framework import serializers

from .models import Profession, Skill, SkillOfWarrior, Warrior


class RaceChoiceField(serializers.ChoiceField):
    """Accept the stored race code and show its Russian label in API responses."""

    def to_representation(self, value):
        return dict(Warrior.RACE_CHOICES).get(value, value)


class ProfessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profession
        fields = "__all__"


class SkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill
        fields = "__all__"


class SkillOfWarriorSerializer(serializers.ModelSerializer):
    skill = SkillSerializer(read_only=True)

    class Meta:
        model = SkillOfWarrior
        fields = ("id", "skill", "level")


class WarriorSerializer(serializers.ModelSerializer):
    race = RaceChoiceField(choices=Warrior.RACE_CHOICES)
    profession = ProfessionSerializer(read_only=True)
    profession_id = serializers.PrimaryKeyRelatedField(
        source="profession",
        queryset=Profession.objects.all(),
        required=False,
        allow_null=True,
        write_only=True,
    )
    warrior_skills = SkillOfWarriorSerializer(many=True, read_only=True)
    skill_ids = serializers.PrimaryKeyRelatedField(
        source="skills",
        many=True,
        queryset=Skill.objects.all(),
        required=False,
        write_only=True,
    )

    class Meta:
        model = Warrior
        fields = (
            "id",
            "name",
            "race",
            "level",
            "profession",
            "profession_id",
            "warrior_skills",
            "skill_ids",
        )
