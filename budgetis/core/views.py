# core/views.py
from pathlib import Path

from django.http import FileResponse
from django.http import Http404
from django.shortcuts import render
from django.urls import reverse
from django.utils.cache import patch_cache_control
from django.views.decorators.cache import cache_page

from budgetis.accounting.quick_lookup import latest_actual_year
from budgetis.accounting.quick_lookup import reference_budget_year
from budgetis.accounting.quick_lookup import responsible_groups

from .models import SiteConfiguration


MAX_HOME_GROUPS = 6


def home_view(request):
    config = SiteConfiguration.get_cached()
    if not request.user.is_authenticated:
        return render(
            request,
            "core/home_public.html",
            {
                "logo": config.logo,
                "commune_name": config.commune_name,
                "login_url": reverse("microsoft_login"),
            },
        )

    year = reference_budget_year()
    my_groups = responsible_groups(request.user, year) if year else []
    return render(
        request,
        "core/home.html",
        {
            "logo": config.logo,
            "commune_name": config.commune_name,
            "login_url": reverse("microsoft_login"),
            "budget_year": year,
            "actual_year": latest_actual_year(year) if year else None,
            "my_groups": my_groups[:MAX_HOME_GROUPS],
            "more_groups": len(my_groups) > MAX_HOME_GROUPS,
        },
    )


@cache_page(60 * 60 * 24 * 7)  # 1 semaine
def favicon_view(request, size: int):
    config = SiteConfiguration.get_cached()
    path = config.generate_favicon(size)
    if not path:
        msg = "Favicon not available"
        raise Http404(msg)
    file_path = Path(config.logo.storage.path(path))
    response = FileResponse(file_path.open("rb"), content_type="image/png")
    patch_cache_control(response, max_age=60 * 60 * 24)
    return response
