from django.urls import path

# from .views.budget_compare import BudgetComparisonView
from .views.comments import AccountCommentCreateView
from .views.comments import AccountCommentDeleteView
from .views.comments import AccountCommentEditView
from .views.comments import AccountCommentsView
from .views.edit import AccountAmountEditView
from .views.explore import AccountByNaturePartialView
from .views.explore import AccountByNatureView
from .views.explore import AccountExplorerView
from .views.explore import AccountPartialView
from .views.explore import AccountStagedResultPartialView
from .views.explore import AccountStagedResultView
from .views.explore import BudgetByNaturePartialView
from .views.explore import BudgetByNatureView
from .views.explore import BudgetExplorerView
from .views.explore import BudgetPartialView
from .views.explore import BudgetStagedResultPartialView
from .views.explore import BudgetStagedResultView
from .views.history import account_history_modal
from .views.quick import QuickAccountView
from .views.quick import QuickGroupView
from .views.quick import QuickLookupView
from .views.quick import QuickResultsView
from .views.reports import MigrationReportView
from .views.settings import FunctionSplitSettingsView
from .views.settings import FunctionSplitUpdateView
from .views.settings import ResponsibilityCreateView
from .views.settings import ResponsibilityDeleteView
from .views.settings import ResponsibilitySettingsView
from .views.settings import ResponsibilityUpdateView


app_name = "accounting"

urlpatterns = [
    path("quick/", QuickLookupView.as_view(), name="quick-lookup"),
    path("quick/results/", QuickResultsView.as_view(), name="quick-results"),
    path("quick/groups/<int:pk>/", QuickGroupView.as_view(), name="quick-group"),
    path("quick/accounts/<int:pk>/", QuickAccountView.as_view(), name="quick-account"),
    path("reports/mch2-migration/", MigrationReportView.as_view(), name="mch2-migration-report"),
    path("settings/responsibilities/", ResponsibilitySettingsView.as_view(), name="responsibility-settings"),
    path("settings/responsibilities/add/", ResponsibilityCreateView.as_view(), name="responsibility-add"),
    path("settings/responsibilities/<int:pk>/edit/", ResponsibilityUpdateView.as_view(), name="responsibility-edit"),
    path(
        "settings/responsibilities/<int:pk>/delete/",
        ResponsibilityDeleteView.as_view(),
        name="responsibility-delete",
    ),
    path("settings/function-splits/", FunctionSplitSettingsView.as_view(), name="function-split-settings"),
    path("settings/function-splits/<int:group_id>/", FunctionSplitUpdateView.as_view(), name="function-split-edit"),
    path("accounts/", AccountExplorerView.as_view(), name="account-explorer"),
    path("accounts/partial/", AccountPartialView.as_view(), name="account-partial"),
    # Budgets
    path("budgets/", BudgetExplorerView.as_view(), name="budget-explorer"),
    path("budgets/partial/", BudgetPartialView.as_view(), name="budget-partial"),
    path("budgets-nature/", BudgetByNatureView.as_view(), name="budget-nature-explorer"),
    path("budgets-nature/partial/", BudgetByNaturePartialView.as_view(), name="budget-nature-partial"),
    path("budgets-staged/", BudgetStagedResultView.as_view(), name="budget-staged-result"),
    path("budgets-staged/partial/", BudgetStagedResultPartialView.as_view(), name="budget-staged-partial"),
    # Actuals by nature
    path("accounts-nature/", AccountByNatureView.as_view(), name="natures"),
    path("accounts-nature/partial/", AccountByNaturePartialView.as_view(), name="accounts-nature-partial"),
    path("accounts-staged/", AccountStagedResultView.as_view(), name="account-staged-result"),
    path("accounts-staged/partial/", AccountStagedResultPartialView.as_view(), name="account-staged-partial"),
    path("history/<int:account_id>/", account_history_modal, name="account-history"),
    path(
        "budgets/<int:account_id>/<str:kind>/edit/",
        AccountAmountEditView.as_view(),
        name="account-amount-edit",
    ),
    path(
        "comments/<int:pk>/edit/",
        AccountCommentEditView.as_view(),
        name="account-comment-edit",
    ),
    path(
        "comments/<int:pk>/delete/",
        AccountCommentDeleteView.as_view(),
        name="account-comment-delete",
    ),
    path(
        "comments/<int:account_id>/<str:kind>/new/",
        AccountCommentCreateView.as_view(),
        name="account-comment-create",
    ),
    path(
        "comments/<int:account_id>/<str:kind>/",
        AccountCommentsView.as_view(),
        name="account-comments",
    ),
    ##path("budget/compare/", BudgetComparisonView.as_view(), name="budget-compare"),
]
