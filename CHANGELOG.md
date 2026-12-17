# Changelog

All notable changes to Budgetis are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed

- **Budget and actuals tables on phones**: one period at a time instead of
  eight columns overflowing the screen. A sticky switcher (e.g. Budget 2027,
  Budget 2026, Actuals 2025) picks the period; account codes wrap and amounts
  stay on one line. Applies to the by-function, by-nature and staged views;
  desktop and print are unchanged.
- **Account history on phones**: shorter amounts on the chart axis and a link
  to the account sheet (amounts per year and comments).
- **Navigation bar**: no longer wraps or overflows on laptop and tablet widths;
  it collapses into the menu button below 1200 px.
- **Quick lookup**: the search stays in the address bar, so the back button
  returns to the results instead of an empty search.
- **Docker images**: install the exact versions pinned in `uv.lock` instead of
  re-resolving from `pyproject.toml`, which had pulled in kombu 5.7.0 (missing
  `packaging` dependency) and crashed the Celery workers.

### Security

- **Dependencies**: upgraded Django 5.2.17 → 5.2.20 and Pillow 12.3.0 → 13.0.0
  (new minimums in `pyproject.toml`), plus urllib3, certifi and the dev tools
  filelock, virtualenv, werkzeug and black, to fix known vulnerabilities.

### Added

- **Quick lookup (mobile)**: a phone-first page to answer "what is the budget
  of X this year?". Search by label word or account code, then open a rubric
  (budget total, accounts with budget N, budget N-1 and last actuals) or an
  account (budget N, last actuals and variance, simple per-year bars instead
  of charts, all comments). Rubrics the user is responsible for are listed by
  default. Reachable from the navbar and a search box on the home page.
- Phones: the page content runs edge to edge instead of floating in a card.

## [1.10.3] - 2026-10-14

### Fixed

- **MCH2 mapping extensions**: a transactional normalization command aligns
  empty and `0` mapping extensions with cleaned `.00` accounts, removing only
  duplicate identical relations. Supports `--dry-run` and preserves MCH1
  extensions, splits and merges. New conversion imports retain `.00`.

## [1.10.2] - 2026-10-14

### Changed

- **Compact zero-amount notes**: budget and actuals zero indicators now share
  a single non-wrapping line beneath the account label, keeping migration
  directories compact when printed.

## [1.10.1] - 2026-10-14

### Added

- **Zero-amount indicators in migration directories**: accounts with both
  charges and revenues at zero are marked separately for the latest budget
  and actuals, with the corresponding year. Missing records are not treated
  as zero, and offsetting amounts are not marked as zero.

### Fixed

- **Migration comparison scope**: statistics and MCH1 origins now use only
  operating accounts from the latest MCH1 budget. Historical accounts absent
  from that budget, balance accounts and investment accounts are excluded.
  The guide identifies its reference budget year.

- **Existing production media volume**: Compose now explicitly uses the
  external `budgetis_media_data` volume, avoiding the ownership warning and
  keeping uploaded files outside Compose's volume lifecycle. The volume must
  already exist before starting the production stack.

## [1.10.0] - 2026-10-14

### Added

- **MCH1 / MCH2 migration report**: the Reports menu includes a printable
  explanation of splits, merges and one-to-one conversions, computed from
  the account crosswalk. Two code directories list destinations and origins,
  with available account labels and explicit missing correspondences.
  A reading guide explains MCH2 functions and natures, the four conversion
  situations and how to use the directories, with cantonal references.
- **Practical conversion examples**: live crosswalk examples illustrate
  ventilation and merging; a real road snow-clearing account explains the
  function, nature and local subdivision without implying amount comparability.
- **Print-ready migration guide**: a communal cover and three teaching pages
  precede the directories. Site colors, Swiss typography, page numbers,
  direction-specific running headings and direct directory links keep the
  long report readable on screen and on A4.

## [1.9.1] - 2026-10-13

### Added

- **Create Sankey categories in the app**: finance staff can add an
  intercommunality or another category from the configuration page, choosing
  its flow group, name, color and display order. Creation returns to the new
  category to add its account-matching rules, preserving the selected scheme.

### Fixed

- **New function splits disabled by default in settings**: new split
  configurations now start enabled, so entering labels produces separate
  Budget and Actuals tables. Saving a disabled configuration explicitly
  explains that its labels are retained but separate tables are not shown.

## [1.9.0] - 2026-10-13

### Added

- **Sankey rule explanations**: the configuration page explains rule
  precedence and overlapping nature-range priorities, with an example.
  Add/edit forms clarify range boundaries, function prefixes, label matching,
  and the distinction between category display order and matching priority.

- **Sankey settings navigation**: a sticky right-hand navigation links to
  each flow group and category. On smaller screens it sits above the rules;
  category names update when edited in place.

- **Platform settings menu**: a right-aligned menu, restricted to admins
  and Bourse members, brings together account responsibles, functional
  group splits, user management and Sankey settings. Responsible assignments
  can be added, changed or removed by year, for a whole group or a single
  function, without Django-admin access. Function overrides remain intact
  when the group responsible changes. Group splits and local labels can now
  be configured in the app, with existing functions suggested automatically.

- **Optional functional group splits (models and reports)**: MCH2 level-4
  groups can be split into separate Budget and Actuals tables by their
  five-digit function, with configurable local labels, comments and
  per-function responsibles. A parent summary retains all comparison totals.
  Unlabelled functions remain visible; disabled splits keep the existing
  presentation. Configuration is independent of years and official reference
  imports.

- **Interactive MCH2 extension cleanup**: `normalize_mch2_extensions` changes
  empty extensions to `00`, retaining the duplicate with nonzero charges or
  revenues. Ambiguous duplicates prompt for a choice; comments are transferred
  to the retained account. Supports `--dry-run` and `--year`, preserves other
  extensions, and rolls back the entire cleanup if cancelled or interrupted.
  Docker usage is documented in `docs/mch2-migration.md`.

### Fixed

- **French Sankey configuration headings**: validated translations for
  Revenue, Intercommunality and Dotation so these headings no longer fall
  back to English; Dotation is no longer mistranslated as amortizations.

- **Navigation menus behind page content**: the navbar now stacks above
  page cards, so the platform settings dropdown remains fully visible.

## [1.8.0] - 2026-10-13

### Added

- **Internal allocations in the staged result**: Budget and Actuals now
  offer an "Include internal allocations" checkbox, enabled by default.
  Groups 39 and 49 are included in operating subtotals and cumulative
  results when checked. Unchecking restores the standard presentation.
  The filter form is hidden when printing.
- **Direct access to the staged result**: links are available on the home
  page and in Budget and Actuals explorers, both by function and by nature.
  Explorer links retain the displayed year and are hidden when printing.

### Changed

- **MCH2-only comparisons in the staged result**: comparison columns are
  shown only when their data uses MCH2. Previous MCH1 years and years
  without data are hidden, including after filter changes and when printed.

## [1.7.9] - 2026-10-08

### Changed

- **MCH2 terminology**: headings follow the chart of accounts of the year
  shown. MCH2 years read "Compte de résultats" and "Comptes par
  classification fonctionnelle"; MCH1 years keep "Compte de fonctionnement"
  and "Comptes par fonction administrative".
- **Negative amounts at import**: a negative debit (e.g. an insurance
  reimbursement on 3010.99) is stored as a credit, and a negative credit as
  a debit, so it shows in the opposite column as MCH2 statements require.
  Already imported data is not changed; reimport it if needed.

### Fixed

- **Credits on charge accounts dropped from totals by nature**: the staged
  income statement and the Sankey only read charges on 3x accounts and
  revenues on 4x accounts, so an insurance reimbursement booked on a charge
  account was ignored, overstating charges and understating the result.
  Amounts are now netted per nature group (MCH2 Recommandation 04, note 7).

## [1.7.8] - 2026-10-08

### Changed

- **Relaunch any finished import**: the admin relaunch action now also
  re-queues successful imports, not only failed ones. Pending or running
  imports are still skipped.
- **Import result in the log**: a finished import now reports how many
  accounts were imported from how many rows, and how many rows were skipped
  because of an invalid account code (with a few examples).

### Fixed

- **Silent "successful" import that changed nothing**: mapping a column to
  "Account code" (meant for a single `function.nature[.sub]` column) next to
  separate Function/Nature columns made every row an invalid code, so the
  import finished as successful without updating any account. Such a mapping
  is now rejected on the mapping screen, and an import that ends with no
  account imported is marked as failed.
- **All-zero extension in a combined code**: a code such as `01100.3000.00`
  now updates the existing account `01100.3000` instead of creating a
  duplicate with sub-account `00`.

## [1.7.7] - 2026-09-09

### Changed

- **Retry failed imports from Django admin**: the relaunch action now only
  queues failed imports, reusing their original file, column mapping and
  options. Queued, running and successful imports are skipped. If queueing
  fails, the log remains failed and can be retried.

### Fixed

- **Import failure with per-function responsibles**: responsibility copying
  now uses the full group/function/year key and only the selected source
  year, avoiding `MultipleObjectsReturned` when a group has several
  function-specific responsibles.
- **Responsible column in MCH2 imports**: row assignments now target the
  account's function without overwriting the group default or neighbouring
  functions' responsibles.

## [1.7.6] - 2026-09-08

### Fixed

- **Per-row responsible not showing when printed**: on a shared account
  group split between several responsibles, each row's own name is now
  printed in parentheses right after its label, on the same line -
  the previous "second line below the label" layout wasn't coming
  through in print.
- **Account extension missing its leading zero**: an account code like
  `720.351.1` now displays as `720.351.01` - the import pipeline
  sometimes drops the leading zero of an extension (Excel reads "01"
  or "00" back as the number 1 or 0), and extensions are
  conventionally 2 digits in the official chart of accounts. A
  2-digit extension is left exactly as stored.

## [1.7.5] - 2026-09-07

### Changed

- **"Show only my accounts" removed from the by-nature pages too**:
  same story as the staged result - grouping by nature code doesn't
  filter by responsibility, so the checkbox never did anything there
  either. Gone from both Budget and Actuals "by nature"; unchanged on
  the main explorer pages, where it does something.

## [1.7.4] - 2026-09-07

### Changed

- **"Show only my accounts" removed from the staged result**: that page
  aggregates the whole commune at once - it's not a per-account
  listing - so the checkbox never actually filtered anything there.
  It's gone from both the Budget and Actuals staged-result pages now;
  unchanged everywhere else.

## [1.7.3] - 2026-09-07

### Added

- **Bookmarkable filter state on Budget/Actuals**: toggling "Show only my
  accounts" or picking a year now updates the address bar (`?year=...` and
  `only_responsible=on`) - reloading, bookmarking, or sharing that link
  reproduces the exact same filtered view instead of resetting to the
  server's own defaults.

## [1.7.2] - 2026-09-07

### Changed

- **"Show only my accounts" hidden for Bourse members**: the checkbox on
  the Budget, Actuals, by-nature, and staged-result pages only appears
  for municipal officers now - GroupResponsibility is a municipal
  officer's own accounts, a concept that doesn't apply to Bourse
  staff, who handle every account. It stays checked by default for
  municipal officers, unchanged. Enforced server-side too, not just
  hidden in the UI.

## [1.7.1] - 2026-09-07

### Changed

- **Staged result detail**: the "présentation échelonnée" (Budget and
  Actuals nav menus) now shows every nature-group line making up each
  section - charges de personnel, biens et services, amortissements,
  etc. - with a subtotal per side, instead of one lumped total for
  the whole operating section. Matches Tableau 04-1 of the MCH2
  handbook line for line; the cascading Résultat d'exploitation /
  opérationnel / total figures are unchanged.

## [1.7.0] - 2026-09-07

### Added

- **Per-function responsibility**: an account group shared by several
  buildings/sites (same 4-digit MCH2 group, distinguished only by the
  5th, commune-specific digit) can now have a different responsible
  officer per site, instead of a single responsible for the whole
  group. In the Django admin, reassigning a responsible from the
  accounts list now offers a choice of scope: the whole group, or
  only the selected accounts' own function(s). In the functional
  explorer, a group whose sites disagree on who's responsible now
  shows the responsible on each account row instead of one (wrong)
  summary line.

## [1.6.1] - 2026-09-05

### Added

- A "Reactivate" button now appears in place of "Deactivate" for an
  already-inactive user in the management table - deactivation
  wasn't reversible from the app before this.

### Changed

- Users in the management table and dropdowns are now ordered by
  trigram rather than full name (which mixed first names in), and
  deactivated users sort to the bottom of the table, with their row
  dimmed to make their status obvious at a glance.
- Added icons throughout the user management page (invite, edit,
  deactivate, reactivate, Bourse).

## [1.6.0] - 2026-09-05

### Changed

- **User management page redesign**: the separate "Edit a user" and
  "Deactivate a user" dropdown pickers are replaced by a single table
  listing every other user, with an Edit and (where applicable) a
  Deactivate button directly on each row - no more picking a name
  from a dropdown to act on it.

## [1.5.0] - 2026-09-05

### Added

- **Edit a user**: on the user management page, an admin can now fix
  an existing user's name, trigram, or municipal officer status
  (`users.change_user`) - not just at invite time. Same admin-only
  permission as deactivation, so Bourse members still can't touch it.

### Fixed

- The "Is Municipal" checkbox on the invite form was untranslated -
  `User.is_municipal` now has a proper, translatable label.

## [1.4.0] - 2026-09-04

### Added

- **Deactivate a user**: on the user management page, an admin can now
  deactivate any existing account (`users.change_user`) - deactivated
  users can no longer sign in, and this is reversible from the Django
  admin. Deliberately not available to Bourse members, whose
  co-optation permission (`auth.change_group`) only lets them add
  people to the Bourse, not deactivate anyone.

## [1.3.0] - 2026-09-04

### Added

- **User management page**: a new "Users" page (linked from the nav bar)
  lets an admin invite a future municipal officer or finance staff member
  by email - no Django-admin access required, and the created account can
  never be an admin itself. Any current member of the "Bourse" permission
  group can also nominate an existing user into that group themselves,
  without needing an admin - a self-service co-optation flow.

## [1.2.0] - 2026-09-04

### Added

- **In-place budget editing**: charges and revenues for the current budget
  year can now be edited directly from the budget-by-function explorer -
  click an amount, type the new value, press Enter or click away to save.
  Restricted to a new "Bourse" permission group (bundling this together
  with the existing Sankey-configuration permissions), so other municipal
  officers still see a read-only figure. Prior years' budgets and actuals
  stay locked.

### Changed

- Every dependency, including Django, refreshed to its latest version -
  Django stays on the 5.2 LTS line (long-term support) rather than
  jumping to the newer, short-support 6.x line, since this app isn't
  upgraded on a tight cadence.

### Fixed

- Uploading a file with an unsupported extension in the BDI import
  crashed with an unrelated error instead of showing the intended
  message.
- A duplicate email address showed Django's generic uniqueness error
  instead of the intended, friendlier message.

## [1.1.0] - 2026-09-04

### Added

- **Sankey configuration page**: an overview, per accounting scheme, of
  exactly how each Sankey category is built - its nature-range, function +
  nature, exact-code and label rules - reachable from a "Réglages" button on
  the Sankey page, pre-filtered to whichever scheme the selected year uses.
  Every rule and category is editable in place (no more redirect to Django
  admin), restricted to finance staff via a dedicated permission.
- **Sankey hover breakdowns**: hovering a node or link now shows which
  accounts or categories feed it, largest first, instead of just a total.
- A new rule type distinguishes accounts that share the same MCH2 nature but
  are actually paid to different bodies depending on which municipal
  function pays - needed for intercommunal association dues (AISGE, APEC,
  RAT...) that all share nature 3612.

### Changed

- Sankey branches reached directly from the household with no further
  breakdown (dotations, result) now stop at the same column as
  Canton/Intercommunalities/Commune, instead of being pushed all the way to
  the diagram's rightmost column.
- Sankey node labels for a category with nothing upstream or downstream of
  it (a pure revenue source, or a leaf with nothing feeding out of it) are
  now drawn beside the node instead of overlapping the flow's color.
- The main content area now uses more of the available width on larger
  screens.
- Sankey page controls (year, budget toggle, exports, settings) moved into a
  narrow left column, giving the chart itself more vertical room.

### Fixed

- Several buttons across the app used the secondary (yellow) accent color
  instead of the intended primary (green) one.
- A handful of MCH2 accounts were mapped to the wrong Sankey category
  (UAPE and a tax-collection fee account were both misclassified as
  unrelated categories) due to a crosswalk artifact from the MCH1 import.
- Missing or duplicated French translations across the new Sankey
  configuration screens.

## [1.0.0] - 2026-09-01

First production release, for the municipality of Genolier.

### Added

- **Budget & actuals explorer**: browse budgets and annual accounts (comptes) by
  functional group, with multi-year comparison (actuals vs budget vs prior year),
  percentage variance, and a filter to show only the accounts a user is
  responsible for.
- **Account history**: a per-account chart (budget vs actuals over time),
  accessible from any account row.
- **Comments**: per-account annotations explaining variances, attached to
  charges or revenues independently.
- **Group responsibility**: assign a municipal officer (by trigram) to an
  account group for a given year; ancestor group levels (SuperGroup, MetaGroup)
  display a responsible automatically when every function underneath agrees,
  purely for the report - never stored at that level.
- **Reports by nature**: budgets and actuals grouped by nature code (charges
  30-39, revenues 40-49) instead of functional group, with a printable layout.
- **Sankey diagram**: visualizes the communal household - revenue flows into
  the commune, and expenditure flows out to the Canton, intercommunalities, and
  the commune's own operations.
- **BDI Excel import**: upload a finance-software export, map its columns, and
  import budget or actuals data asynchronously (Celery), with a dry-run mode
  and an import log.
- **MCH2 migration support**: the accounting model now supports both MCH1 and
  MCH2 numbering side by side.
  - The official MCH2 functional classification (N1-N4) is imported from the
    canton's reference file.
  - Genolier's own MCH1-to-MCH2 crosswalk is imported from their conversion
    file, correctly handling one-to-one, merged, and split account mappings.
  - A zero-value MCH2 account skeleton can be bootstrapped for a new year ahead
    of any real import, without ever overwriting real figures once they land.
  - The account history chart bridges the scheme switch automatically: merged
    accounts sum their MCH1 predecessors, split accounts show no fabricated
    history (with the ambiguous origins listed instead), and a marker on the
    chart shows exactly when the switch happened.
  - Explorer comparison columns (prior year, two years prior) are hidden
    entirely - not shown blank or zero - whenever the compared year uses a
    different accounting scheme, since the two aren't meaningfully comparable.
- **Admin tooling**: bulk actions to hide/show accounts in the report, bulk
  reassignment of group responsibility, site branding configuration (logo,
  commune name, colors), and the account/group/comment management screens.
- **Authentication**: email/password login with invite-only signup restricted
  to pre-authorized email addresses (django-allauth).

### Fixed

- The "only my accounts" filter no longer silently shows every account when a
  user has no group responsibility for the year - it now correctly shows none.
- The actuals-explorer fallback to budget data (shown when a year's actuals
  aren't imported yet) no longer issues one extra database query per account
  for its comments.
- Account group auto-assignment no longer fails when a group code happens to
  collide with one at a different level of the hierarchy.
