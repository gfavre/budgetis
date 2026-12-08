"""
Mobile-first quick lookup: search an account or a rubric and read its figures at a glance.
"""

from dataclasses import dataclass
from decimal import Decimal

from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404
from django.utils.cache import patch_vary_headers
from django.views.generic import TemplateView

from budgetis.common.models import ChartScheme

from ..models import Account
from ..models import AccountComment
from ..models import AccountGroup
from ..models import GroupResponsibility
from ..quick_lookup import MIN_QUERY_LENGTH
from ..quick_lookup import account_amount
from ..quick_lookup import budget_years
from ..quick_lookup import group_account_lines
from ..quick_lookup import group_totals
from ..quick_lookup import latest_actual_year
from ..quick_lookup import reference_budget_year
from ..quick_lookup import responsible_groups
from ..quick_lookup import search
from ..scheme_transition import classify_mch2_account
from .history import account_series
from .history import history_years
from .history import scheme_switch_year


YEAR_PARAM = "year"
QUERY_PARAM = "q"
FULL_BAR = 100
HTMX_HEADER = "HX-Request"
HTMX_TRUE = "true"


def _requested_year(request) -> int | None:
    try:
        return int(request.GET.get(YEAR_PARAM, ""))
    except ValueError:
        return None


class QuickYearMixin:
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["year"] = reference_budget_year(_requested_year(self.request))
        return context


class QuickLookupView(LoginRequiredMixin, QuickYearMixin, TemplateView):
    template_name = "accounting/quick/lookup.html"
    results_template_name = "accounting/quick/partials/results.html"

    def get_template_names(self):
        # While typing, HTMX asks the same URL (kept in the address bar for the back button) for the list only.
        if self.request.headers.get(HTMX_HEADER) == HTMX_TRUE:
            return [self.results_template_name]
        return [self.template_name]

    def render_to_response(self, context, **response_kwargs):
        response = super().render_to_response(context, **response_kwargs)
        # Same URL, two bodies: stop the browser cache from replaying the bare list on "back".
        patch_vary_headers(response, (HTMX_HEADER,))
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        year = context["year"]
        query = self.request.GET.get(QUERY_PARAM, "")
        context.update(
            {
                "years": budget_years(),
                "query": query,
                "results": search(query, year) if year else None,
                "my_groups": responsible_groups(self.request.user, year) if year else [],
                "min_query_length": MIN_QUERY_LENGTH,
            }
        )
        return context


def _responsible(group: AccountGroup, year: int):
    responsibility = (
        GroupResponsibility.objects.filter(group=group, year=year, function="").select_related("responsible").first()
    )
    return responsibility.responsible if responsibility else None


class QuickGroupView(LoginRequiredMixin, QuickYearMixin, TemplateView):
    template_name = "accounting/quick/group.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        group = get_object_or_404(AccountGroup, pk=self.kwargs["pk"])
        year = context["year"]
        actual_year = latest_actual_year(year) if year else None
        lines = group_account_lines(group, year, actual_year) if year else []
        totals = group_totals(group)
        context.update(
            {
                "group": group,
                "actual_year": actual_year,
                "previous_year": year - 1 if year else None,
                "current": next((row for row in totals if row.year == year), None),
                "totals": totals,
                "lines": [line for line in lines if not line.is_empty],
                "empty_lines": [line for line in lines if line.is_empty],
                "responsible": _responsible(group, year) if year else None,
            }
        )
        return context


@dataclass
class YearFigures:
    year: int
    budget: Decimal | None
    actual: Decimal | None
    budget_width: int = 0
    actual_width: int = 0

    @property
    def variance(self) -> Decimal | None:
        if self.budget is None or self.actual is None:
            return None
        return self.actual - self.budget


def _to_decimal(value: float | None) -> Decimal | None:
    return None if value is None else Decimal(str(value))


def account_year_figures(account: Account) -> list[YearFigures]:
    """Budget and actuals per year, MCH1 predecessors included, most recent first, with bar widths."""
    origin = None
    switch_year = None
    if account.scheme == ChartScheme.MCH2:
        origin = classify_mch2_account(account.function, account.nature, account.sub_account)
        switch_year = scheme_switch_year()
    years = history_years(account)
    actuals, budgets = account_series(account, origin, switch_year, years)
    figures = [
        YearFigures(year=year, budget=_to_decimal(budget), actual=_to_decimal(actual))
        for year, budget, actual in zip(years, budgets, actuals, strict=True)
        if budget is not None or actual is not None
    ]
    peak = max((value for f in figures for value in (f.budget, f.actual) if value), default=0)
    if peak:
        for f in figures:
            f.budget_width = round(FULL_BAR * (f.budget or 0) / peak)
            f.actual_width = round(FULL_BAR * (f.actual or 0) / peak)
    return list(reversed(figures))


class QuickAccountView(LoginRequiredMixin, QuickYearMixin, TemplateView):
    template_name = "accounting/quick/account.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        account = get_object_or_404(Account.objects.select_related("group"), pk=self.kwargs["pk"])
        year = context["year"] if context["year"] is not None else account.year
        same_code = Account.objects.filter(
            scheme=account.scheme,
            function=account.function,
            nature=account.nature,
            sub_account=account.sub_account,
        )
        budget = same_code.filter(year=year, is_budget=True).first()
        if budget is None:
            # The selected year is in another chart scheme (MCH1 vs MCH2): fall back on the account's own year.
            year = account.year
            budget = same_code.filter(year=year, is_budget=True).first()
        actual_year = latest_actual_year(year)
        actual = account_amount(same_code.filter(year=actual_year, is_budget=False).first()) if actual_year else None
        actual_year_budget = (
            account_amount(same_code.filter(year=actual_year, is_budget=True).first()) if actual_year else None
        )
        actual_variance = actual - actual_year_budget if None not in (actual, actual_year_budget) else None
        comments = (
            AccountComment.objects.filter(account__in=same_code)
            .select_related("account", "author")
            .order_by("-account__year", "account__is_budget", "-created_at")
        )
        context.update(
            {
                "year": year,
                "account": budget or account,
                "budget": account_amount(budget),
                "actual_year": actual_year,
                "actual": actual,
                "actual_year_budget": actual_year_budget,
                "actual_variance": actual_variance,
                "has_current_actuals": actual_year == year,
                "figures": account_year_figures(account),
                "comments": comments,
                "responsible": _responsible(account.group, year) if account.group else None,
            }
        )
        return context
