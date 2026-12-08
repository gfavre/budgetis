from http import HTTPStatus

import pytest
from django.urls import reverse

from budgetis.users.tests.factories import UserFactory


pytestmark = pytest.mark.django_db


class TestHomeView:
    def test_anonymous_sees_public_home(self, client, site_configuration_with_logo):
        response = client.get(reverse("home"))

        assert response.status_code == HTTPStatus.OK
        assert "core/home_public.html" in [t.name for t in response.templates]

    def test_signed_in_home_offers_the_quick_lookup(self, client, site_configuration_with_logo):
        client.force_login(UserFactory())

        response = client.get(reverse("home"))

        assert response.status_code == HTTPStatus.OK
        assert reverse("accounting:quick-lookup") in response.content.decode()
