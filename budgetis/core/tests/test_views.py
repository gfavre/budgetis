from http import HTTPStatus

import pytest
from django.urls import reverse

from budgetis.accounting.tests.factories import AccountGroupFactory
from budgetis.accounting.tests.factories import AvailableYearFactory
from budgetis.accounting.tests.factories import GroupResponsibilityFactory
from budgetis.core.views import MAX_HOME_GROUPS
from budgetis.finance.models import AvailableYear
from budgetis.users.tests.factories import UserFactory


pytestmark = pytest.mark.django_db


class TestHomeView:
    def test_anonymous_sees_public_home(self, client, site_configuration_with_logo):
        response = client.get(reverse("home"))

        assert response.status_code == HTTPStatus.OK
        assert "core/home_public.html" in [t.name for t in response.templates]

    def test_shows_budget_and_last_closed_years(self, client, site_configuration_with_logo):
        AvailableYearFactory(year=2026, type=AvailableYear.YearType.BUDGET)
        AvailableYearFactory(year=2025, type=AvailableYear.YearType.ACTUAL)
        client.force_login(UserFactory())

        response = client.get(reverse("home"))

        assert response.status_code == HTTPStatus.OK
        assert response.context["budget_year"] == 2026  # noqa: PLR2004
        assert response.context["actual_year"] == 2025  # noqa: PLR2004

    def test_lists_a_capped_number_of_my_rubrics(self, client, site_configuration_with_logo):
        AvailableYearFactory(year=2026, type=AvailableYear.YearType.BUDGET)
        user = UserFactory()
        for _ in range(MAX_HOME_GROUPS + 1):
            GroupResponsibilityFactory(group=AccountGroupFactory(), year=2026, responsible=user)
        client.force_login(user)

        response = client.get(reverse("home"))

        assert len(response.context["my_groups"]) == MAX_HOME_GROUPS
        assert response.context["more_groups"] is True

    def test_works_without_any_imported_year(self, client, site_configuration_with_logo):
        client.force_login(UserFactory())

        response = client.get(reverse("home"))

        assert response.status_code == HTTPStatus.OK
        assert response.context["budget_year"] is None
