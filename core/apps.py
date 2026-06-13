from django.apps import AppConfig


class CoreConfig(AppConfig):
    name = 'core'
    verbose_name = 'Gestión Parafarmacia'

    def ready(self):
        import core.signals
        import core.models_moods
