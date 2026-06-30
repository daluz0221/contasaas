from functools import wraps  # cambios fase 2

from django.http import Http404  # cambios fase 2


def feature_required(flag_name):  # cambios fase 2
    def decorator(view_func):  # cambios fase 2
        @wraps(view_func)  # cambios fase 2
        def wrapped(request, *args, **kwargs):  # cambios fase 2
            tenant = getattr(request, "tenant", None)  # cambios fase 2
            if tenant is None or not getattr(tenant, flag_name, False):  # cambios fase 2
                raise Http404("Funcionalidad no disponible.")  # cambios fase 2
            return view_func(request, *args, **kwargs)  # cambios fase 2

        return wrapped  # cambios fase 2

    return decorator  # cambios fase 2
