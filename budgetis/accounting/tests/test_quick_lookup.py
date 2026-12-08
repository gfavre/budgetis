from datetime import date
from decimal import Decimal
from http import HTTPStatus
from unittest.mock import patch

import pytest
from django.urls import reverse

from budgetis.accounting.quick_lookup import group_account_lines
from budgetis.accounting.quick_lookup import reference_budget_year
from budgetis.accounting.quick_lookup import search
from budgetis.accounting.tests.factories import AccountCommentFactory
from budgetis.accounting.tests.factories import AccountFactory
from budgetis.accounting.tests.factories import AccountGroupFactory
from budgetis.accounting.tests.factories import AvailableYearFactory
from budgetis.accounting.tests.factories import GroupResponsibilityFactory
from budgetis.accounting.views.quick import account_year_figures
from budgetis.finance.models import AvailableYear
from budgetis.users.tests.factories import UserFactory


pytestmark = pytest.mark.django_db

LOGIN_URL = "/accounts/login/"
BUDGET = AvailableYear.YearType.BUDGET
ACTUAL = AvailableYear.YearType.ACTUAL
TODAY = "budgetis.accounting.quick_lookup.timezone.localdate"


def on_year(year: int):
    return patch(TODAY, new=lambda: date(year, 6, 1))


@pytest.fixture
def it_group():
    """Rubric 190 with one account, budgeted 2025-2026 and closed for 2025."""
    group = AccountGroupFactory(code="190", label="Service informatique")
    for year, kind in ((2025, ACTUAL), (2025, BUDGET), (2026, BUDGET)):
        AvailableYearFactory(year=year, type=kind)
    AccountFactory(
        group=group, function="190", nature="311", label="Achats matériel", year=2026, is_budget=True,
        charges=Decimal(50000),
    )  # fmt: skip
    AccountFactory(
        group=group, function="190", nature="311", label="Achats matériel", year=2025, is_budget=True,
        charges=Decimal(8000),
    )  # fmt: skip
    AccountFactory(
        group=group, function="190", nature="311", label="Achats matériel", year=2025, is_budget=False,
        charges=Decimal(15000),
    )  # fmt: skip
    return group


class TestReferenceBudgetYear:
    @on_year(2026)
    def test_defaults_to_the_current_calendar_year(self, it_group):
        assert reference_budget_year() == 2026  # noqa: PLR2004

    @on_year(2030)
    def test_falls_back_on_the_latest_budget(self, it_group):
        assert reference_budget_year() == 2026  # noqa: PLR2004

    def test_keeps_an_existing_requested_year(self, it_group):
        assert reference_budget_year(2025) == 2025  # noqa: PLR2004

    @on_year(2026)
    def test_ignores_an_unknown_requested_year(self, it_group):
        assert reference_budget_year(1999) == 2026  # noqa: PLR2004

    def test_none_without_any_budget(self):
        assert reference_budget_year() is None


class TestSearch:
    def test_matches_group_label_word(self, it_group):
        results = search("informatique", 2026)

        assert results.groups == [it_group]
        assert [a.full_code for a in results.accounts] == ["190.311"]

    def test_every_word_must_match(self, it_group):
        assert search("informatique piscine", 2026).is_empty

    def test_matches_code_prefix(self, it_group):
        results = search("190.31", 2026)

        assert [a.full_code for a in results.accounts] == ["190.311"]
        assert results.groups == []

    def test_matches_group_code(self, it_group):
        assert search("19", 2026).groups == [it_group]

    def test_restricts_to_the_budget_year(self, it_group):
        accounts = search("achats", 2025).accounts

        assert [(a.year, a.is_budget) for a in accounts] == [(2025, True)]

    def test_ignores_too_short_queries(self, it_group):
        assert search("1", 2026).is_empty


class TestGroupAccountLines:
    def test_budget_previous_budget_and_actuals(self, it_group):
        (line,) = group_account_lines(it_group, 2026, 2025)

        assert (line.budget, line.previous_budget, line.actual) == (50000, 8000, 15000)

    def test_flags_accounts_without_any_amount(self, it_group):
        AccountFactory(group=it_group, function="190", nature="310", year=2026, is_budget=True, charges=0)

        lines = group_account_lines(it_group, 2026, 2025)

        assert [line.is_empty for line in lines] == [True, False]


class TestAccountYearFigures:
    def test_most_recent_first_with_bar_widths(self, it_group):
        account = it_group.accounts.get(year=2026, is_budget=True)

        figures = account_year_figures(account)

        assert [f.year for f in figures] == [2026, 2025]
        assert figures[0].budget_width == 100  # noqa: PLR2004
        assert figures[0].actual is None
        assert figures[1].variance == 7000  # noqa: PLR2004


class TestQuickLookupView:
    def test_login_required(self, client):
        response = client.get(reverse("accounting:quick-lookup"))

        assert response.status_code == HTTPStatus.FOUND
        assert LOGIN_URL in response.url

    def test_lists_matches(self, client, site_configuration_with_logo, it_group):
        client.force_login(UserFactory())

        response = client.get(reverse("accounting:quick-lookup"), {"q": "informatique", "year": 2026})

        assert response.status_code == HTTPStatus.OK
        assert "Achats matériel" in response.content.decode()

    def test_shows_my_rubrics_without_query(self, client, site_configuration_with_logo, it_group):
        user = UserFactory()
        GroupResponsibilityFactory(group=it_group, year=2026, responsible=user)
        client.force_login(user)

        response = client.get(reverse("accounting:quick-lookup"), {"year": 2026})

        assert response.context["my_groups"] == [it_group]


class TestQuickLookupHtmxRequest:
    def test_renders_results_only(self, client, it_group):
        client.force_login(UserFactory())

        response = client.get(
            reverse("accounting:quick-lookup"), {"q": "190", "year": 2026}, headers={"HX-Request": "true"}
        )

        assert response.status_code == HTTPStatus.OK
        assert "<html" not in response.content.decode()
        assert "Service informatique" in response.content.decode()

    def test_varies_on_htmx_header(self, client, site_configuration_with_logo, it_group):
        client.force_login(UserFactory())

        response = client.get(reverse("accounting:quick-lookup"), {"q": "190", "year": 2026})

        assert "HX-Request" in response["Vary"]


class TestQuickGroupView:
    def test_login_required(self, client, it_group):
        response = client.get(reverse("accounting:quick-group", args=[it_group.pk]))

        assert response.status_code == HTTPStatus.FOUND
        assert LOGIN_URL in response.url

    def test_shows_current_budget_total(self, client, site_configuration_with_logo, it_group):
        client.force_login(UserFactory())

        response = client.get(reverse("accounting:quick-group", args=[it_group.pk]), {"year": 2026})

        assert response.status_code == HTTPStatus.OK
        assert response.context["current"].budget_charges == 50000  # noqa: PLR2004
        assert response.context["actual_year"] == 2025  # noqa: PLR2004


class TestQuickAccountView:
    def test_login_required(self, client, it_group):
        account = it_group.accounts.get(year=2026, is_budget=True)

        response = client.get(reverse("accounting:quick-account", args=[account.pk]))

        assert response.status_code == HTTPStatus.FOUND
        assert LOGIN_URL in response.url

    def test_budget_last_actuals_and_comments(self, client, site_configuration_with_logo, it_group):
        account = it_group.accounts.get(year=2026, is_budget=True)
        closed = it_group.accounts.get(year=2025, is_budget=False)
        AccountCommentFactory(account=closed, content="Remplacement des serveurs")
        client.force_login(UserFactory())

        response = client.get(reverse("accounting:quick-account", args=[closed.pk]), {"year": 2026})

        assert response.status_code == HTTPStatus.OK
        assert response.context["account"] == account
        assert response.context["budget"] == 50000  # noqa: PLR2004
        assert response.context["actual"] == 15000  # noqa: PLR2004
        assert response.context["actual_variance"] == 7000  # noqa: PLR2004
        assert response.context["has_current_actuals"] is False
        assert "Remplacement des serveurs" in response.content.decode()

    def test_falls_back_on_the_account_year_across_schemes(self, client, site_configuration_with_logo, it_group):
        """An account that only exists in another year (e.g. a new MCH2 code) still shows its own budget."""
        AvailableYearFactory(year=2027, type=BUDGET)
        new_code = AccountFactory(group=it_group, function="190", nature="317", year=2027, is_budget=True)
        client.force_login(UserFactory())

        response = client.get(reverse("accounting:quick-account", args=[new_code.pk]), {"year": 2026})

        assert response.status_code == HTTPStatus.OK
        assert response.context["year"] == 2027  # noqa: PLR2004
        assert response.context["budget"] == new_code.charges
