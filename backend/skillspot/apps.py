from django.apps import AppConfig


class SkillspotConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'skillspot'
    verbose_name = 'SkillSpot'

    def ready(self):
        from skillspot.cache_invalidation import connect
        connect()
