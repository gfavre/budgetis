"""
Quick lookup: answer "what is the budget of X this year?" from a phone.

Pure query helpers - the views in `views/quick.py` only arrange their results.
"""

import re
from dataclasses import dataclass
from dataclasses import field
from decimal import Decimal

from django.db.models import Q
from django.db.models import Sum
from django.utils import timezone

from budgetis.finance.models import AvailableYear

from .models import Account
from .models import AccountGroup
from .models import GroupResponsibility


MAX_ACCOUNT_RESULTS = 30
MAX_GROUP_RESULTS = 10
MIN_QUERY_LENGTH = 2
CODE_QUERY_RE = re.compile(r"^[\d.]+$")
CODE_SEPARATOR = "."
ZERO = Decimal(0)


def budget_years() -> list[int]:
    return sorted(
        AvailableYear.objects.filter(type=AvailableYear.YearType.BUDGET).values_list("year", flat=True).distinct(),
        reverse=True,
    )


def reference_budget_year(requested: int | None = None) -> int | None:
    """
    The budget year a question like "this year" refers to: the requested one
    when it exists, else the current calendar year, else the most recent budget.
    """
    years = budget_years()
    if not years:
        return None
    if requested in years:
        return requested
    current = timezone.localdate().year
    return current if current in years else years[0]


def latest_actual_year(up_to: int) -> int | None:
    """Most recent closed accounts year not after `up_to`."""
    return (
        AvailableYear.objects.filter(type=AvailableYear.YearType.ACTUAL, year__lte=up_to)
        .order_by("-year")
        .values_list("year", flat=True)
        .first()
    )


def account_amount(account: Account | None) -> Decimal | None:
    """The account's single meaningful amount (charges, or revenues for revenue accounts)."""
    if account is None:
        return None
    return account.absolute_value or ZERO


@dataclass
class SearchResults:
    groups: list[AccountGroup] = field(default_factory=list)
    accounts: list[Account] = field(default_factory=list)

    @property
    def is_empty(self) -> bool:
        return not self.groups and not self.accounts


def _code_filters(query: str) -> tuple[Q, Q]:
    """Account / group filters for a code such as `190`, `190.31` or `02230.3158`."""
    function, _sep, rest = query.partition(CODE_SEPARATOR)
    nature, _sep, sub_account = rest.partition(CODE_SEPARATOR)
    if not rest:
        return Q(function__startswith=function), Q(code__startswith=function)
    account_filter = Q(function=function, nature__startswith=nature)
    if sub_account:
        # Imports sometimes drop the leading zero of a sub-account ("01" stored as "1").
        unpadded = sub_account.lstrip("0") or sub_account
        account_filter = Q(function=function, nature=nature) & (
            Q(sub_account__startswith=sub_account) | Q(sub_account__startswith=unpadded)
        )
    return account_filter, Q(pk__in=[])


def _text_filters(query: str) -> tuple[Q, Q]:
    """Every word must appear in the account label or its group's label."""
    account_filter = Q()
    group_filter = Q()
    for word in query.split():
        account_filter &= Q(label__icontains=word) | Q(group__label__icontains=word)
        group_filter &= Q(label__icontains=word)
    return account_filter, group_filter


def search(query: str, year: int) -> SearchResults:
    query = query.strip()
    if len(query) < MIN_QUERY_LENGTH:
        return SearchResults()

    if CODE_QUERY_RE.match(query):
        account_filter, group_filter = _code_filters(query.strip(CODE_SEPARATOR))
    else:
        account_filter, group_filter = _text_filters(query)

    budget_accounts = Account.objects.filter(year=year, is_budget=True)
    accounts = list(
        budget_accounts.filter(account_filter)
        .select_related("group")
        .order_by("function", "nature", "sub_account")[:MAX_ACCOUNT_RESULTS]
    )
    groups = list(
        AccountGroup.objects.filter(group_filter, accounts__in=budget_accounts)
        .distinct()
        .order_by("code")[:MAX_GROUP_RESULTS]
    )
    return SearchResults(groups=groups, accounts=accounts)


def responsible_groups(user, year: int) -> list[AccountGroup]:
    """Groups the user answers for in `year` - the default list for a municipal officer."""
    group_ids = GroupResponsibility.objects.filter(responsible=user, year=year).values("group_id")
    return list(AccountGroup.objects.filter(pk__in=group_ids).order_by("code"))


@dataclass
class GroupTotals:
    year: int
    budget_charges: Decimal | None = None
    budget_revenues: Decimal | None = None
    actual_charges: Decimal | None = None
    actual_revenues: Decimal | None = None


def group_totals(group: AccountGroup) -> list[GroupTotals]:
    """Charges and revenues of a group, budget vs actuals, most recent year first."""
    rows = (
        Account.objects.filter(group=group)
        .values("year", "is_budget")
        .annotate(charges=Sum("charges"), revenues=Sum("revenues"))
    )
    by_year: dict[int, GroupTotals] = {}
    for row in rows:
        totals = by_year.setdefault(row["year"], GroupTotals(year=row["year"]))
        if row["is_budget"]:
            totals.budget_charges, totals.budget_revenues = row["charges"], row["revenues"]
        else:
            totals.actual_charges, totals.actual_revenues = row["charges"], row["revenues"]
    return [by_year[year] for year in sorted(by_year, reverse=True)]


@dataclass
class AccountLine:
    """One account of a group, with the three amounts asked about most often."""

    account: Account
    budget: Decimal | None
    previous_budget: Decimal | None
    actual: Decimal | None

    @property
    def is_empty(self) -> bool:
        return not any((self.budget, self.previous_budget, self.actual))


def _account_key(account: Account) -> tuple[str, str, str]:
    return account.function, account.nature, account.sub_account


def group_account_lines(group: AccountGroup, year: int, actual_year: int | None) -> list[AccountLine]:
    """Budget `year`, budget `year - 1` and actuals `actual_year` of every account of the group."""
    previous_year = year - 1
    rows = Account.objects.filter(
        Q(year__in=(year, previous_year), is_budget=True) | Q(year=actual_year, is_budget=False),
        group=group,
    )
    by_key: dict[tuple[str, str, str], dict[tuple[int, bool], Account]] = {}
    for row in rows:
        by_key.setdefault(_account_key(row), {})[(row.year, row.is_budget)] = row

    lines = []
    for amounts in by_key.values():
        current = amounts.get((year, True))
        if current is None:
            continue
        lines.append(
            AccountLine(
                account=current,
                budget=account_amount(current),
                previous_budget=account_amount(amounts.get((previous_year, True))),
                actual=account_amount(amounts.get((actual_year, False))) if actual_year else None,
            )
        )
    return sorted(lines, key=lambda line: _account_key(line.account))
