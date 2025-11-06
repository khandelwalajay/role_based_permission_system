from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required, user_passes_test
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.models import Group
from .models import Project
from .forms import ProjectForm

# --- Role check helpers ---
def is_admin(user):
    """Admin = Superuser or belongs to Admin group"""
    return user.is_superuser or user.groups.filter(name='Admin').exists()

def is_manager(user):
    """Manager = belongs to Manager group (superuser NOT included)"""
    return user.groups.filter(name='Manager').exists()  # 🔥 fixed line


# --- Dashboards ---
@login_required
def home(request):
    return render(request, 'core/home.html')

@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    return render(request, 'core/admin_dashboard.html')

@login_required
@user_passes_test(is_manager)
def manager_dashboard(request):
    return render(request, 'core/manager_dashboard.html')


# --- Project CRUD ---
@login_required
def project_list(request):
    """
    Admins & Managers -> see all projects
    Normal users -> see only their own projects
    """
    if is_admin(request.user) or is_manager(request.user):
        projects = Project.objects.all()
    else:
        projects = Project.objects.filter(owner=request.user)
    return render(request, 'core/projects/list.html', {'projects': projects})


@login_required
@permission_required('core.add_project', raise_exception=True)
def project_add(request):
    """Any user with add permission can create; owner auto set."""
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            proj = form.save(commit=False)
            proj.owner = request.user
            proj.save()
            messages.success(request, '✅ Project created successfully.')
            return redirect('core:projects')
    else:
        form = ProjectForm()
    return render(request, 'core/projects/form.html', {'form': form, 'title': 'Add Project'})


@login_required
@permission_required('core.change_project', raise_exception=True)
def project_edit(request, pk):
    """Only owner OR Admin/Manager can edit."""
    proj = get_object_or_404(Project, pk=pk)

    # 🧠 Owner-only edit restriction
    if not (is_admin(request.user) or is_manager(request.user) or proj.owner == request.user):
        messages.error(request, "🚫 You don't have permission to edit this project.")
        return redirect('core:projects')

    if request.method == 'POST':
        form = ProjectForm(request.POST, instance=proj)
        if form.is_valid():
            form.save()
            messages.success(request, '✏️ Project updated successfully.')
            return redirect('core:projects')
    else:
        form = ProjectForm(instance=proj)
    return render(request, 'core/projects/form.html', {'form': form, 'title': 'Edit Project'})


@login_required
@permission_required('core.delete_project', raise_exception=True)
def project_delete(request, pk):
    """Only owner OR Admin/Manager can delete."""
    proj = get_object_or_404(Project, pk=pk)

    # 🧠 Owner-only delete restriction
    if not (is_admin(request.user) or is_manager(request.user) or proj.owner == request.user):
        messages.error(request, "🚫 You don't have permission to delete this project.")
        return redirect('core:projects')

    if request.method == 'POST':
        proj.delete()
        messages.success(request, '🗑️ Project deleted successfully.')
        return redirect('core:projects')

    return render(request, 'core/projects/confirm_delete.html', {'project': proj})
