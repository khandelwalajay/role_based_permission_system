from django.core.management.base import BaseCommand
from django.contrib.auth.models import Permission, Group, User
from django.contrib.contenttypes.models import ContentType
from core.models import Project

class Command(BaseCommand):
    help = "Create default roles (Admin, Manager, User) and set permissions."

    def handle(self, *args, **options):
        # Ensure content type exists (after migrations)
        ct = ContentType.objects.get_for_model(Project)

        perms = {
            'add_project': Permission.objects.get(codename='add_project', content_type=ct),
            'change_project': Permission.objects.get(codename='change_project', content_type=ct),
            'delete_project': Permission.objects.get(codename='delete_project', content_type=ct),
            'view_project': Permission.objects.get(codename='view_project', content_type=ct),
        }

        admin_group, _ = Group.objects.get_or_create(name='Admin')
        manager_group, _ = Group.objects.get_or_create(name='Manager')
        user_group, _ = Group.objects.get_or_create(name='User')

        # Admin gets all permissions
        admin_group.permissions.set(Permission.objects.filter(content_type=ct))
        # Manager gets view + change
        manager_group.permissions.set([perms['view_project'], perms['change_project']])
        # User gets only view and add their own through views logic (we still need add permission to create)
        user_group.permissions.set([perms['view_project'], perms['add_project']])

        self.stdout.write(self.style.SUCCESS('Roles and permissions created/updated.'))
