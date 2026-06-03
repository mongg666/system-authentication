from django.core.management.base import BaseCommand
from core.models import Resource, Action, Permission, Role, User, UserRole


class Command(BaseCommand):
    help = 'Заполняет БД тестовыми данными'

    def handle(self, *args, **options):
        # Ресурсы
        products, _ = Resource.objects.get_or_create(
            name='products', defaults={'description': 'Товары'}
        )
        orders, _ = Resource.objects.get_or_create(
            name='orders', defaults={'description': 'Заказы'}
        )

        # Действия
        view, _ = Action.objects.get_or_create(
            name='view', defaults={'description': 'Просмотр'}
        )
        create, _ = Action.objects.get_or_create(
            name='create', defaults={'description': 'Создание'}
        )
        update, _ = Action.objects.get_or_create(
            name='update', defaults={'description': 'Обновление'}
        )
        delete, _ = Action.objects.get_or_create(
            name='delete', defaults={'description': 'Удаление'}
        )

        # Разрешения
        perms = {}
        for res in [products, orders]:
            for act in [view, create, update, delete]:
                perm, _ = Permission.objects.get_or_create(resource=res, action=act)
                perms[f'{res.name}.{act.name}'] = perm

        # Роли
        admin_role, _ = Role.objects.get_or_create(
            name='admin', defaults={'description': 'Администратор'}
        )
        admin_role.permissions.set(perms.values())

        manager_role, _ = Role.objects.get_or_create(
            name='manager', defaults={'description': 'Менеджер'}
        )
        manager_role.permissions.add(
            perms['products.view'], perms['orders.view']
        )

        # Пользователи
        admin_user, created = User.objects.get_or_create(
            email='admin@example.com',
            defaults={
                'first_name': 'Админ',
                'last_name': 'Админов',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            admin_user.set_password('admin')
            admin_user.save()
        UserRole.objects.get_or_create(user=admin_user, role=admin_role)

        manager_user, created = User.objects.get_or_create(
            email='manager@example.com',
            defaults={
                'first_name': 'Менеджер',
                'last_name': 'Менеджеров',
            }
        )
        if created:
            manager_user.set_password('manager')
            manager_user.save()
        UserRole.objects.get_or_create(user=manager_user, role=manager_role)

        # Обычный пользователь без ролей
        user, created = User.objects.get_or_create(
            email='user@example.com',
            defaults={
                'first_name': 'Пользователь',
                'last_name': 'Обычный',
            }
        )
        if created:
            user.set_password('user')
            user.save()

        self.stdout.write(self.style.SUCCESS('Тестовые данные загружены'))