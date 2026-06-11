def aiis_context(request):
    """
    Makes commonly useful Boolean flags available in all templates.
    """
    is_main_admin = False
    if request.user.is_authenticated:
        if request.user.is_superuser:
            is_main_admin = True
        elif hasattr(request.user, 'userprofile') and request.user.userprofile.role == 'main_admin':
            is_main_admin = True
            
    return {
        'is_main_admin': is_main_admin,
    }
