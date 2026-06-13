from django.apps import AppConfig


class UsersConfig(AppConfig):
    name = 'users'
    verbose_name = 'Gestión de Usuarios'

    def ready(self):
        import users.signals
