# Localization completeness and regression checks

## Current risk

The browser locale catalogue documents an English fallback for missing keys.
That fallback keeps the interface usable, but it can make an incomplete
translation look like a successfully localized screen. The shared UI catalogue
also merges translations for selected additional locales, so the language
selector and the actual coverage of each screen must not be assumed to match.

## Required localization contract

1. Every user-visible string must come from a locale key: navigation, forms,
   dialogs, validation, errors, empty states, tooltips, accessibility labels,
   status badges, dashboards, dynamically rendered results and assistant
   prompts.
2. A missing translation must be reported during development and tests. English
   fallback may remain as a runtime resilience measure, but it must never count
   as translation coverage.
3. Placeholder names and counts must match the English source exactly.
4. Locale direction must be applied to the full relevant interface, including
   dynamically inserted components. Arabic and Hebrew require RTL layout.
5. Language changes must update already-rendered and newly-rendered content,
   not only the initial page load.
6. User-generated text, book titles, quotations, identifiers, scientific
   nomenclature and source metadata must not be machine-translated as if they
   were interface labels.
7. Do not silently label a locale as complete while keys are missing or
   untranslated. Report coverage and unresolved keys by screen/module.

## Regression workflow

- Maintain one canonical source-key inventory for each browser application.
- Compare every supported locale against that inventory.
- Fail CI for missing keys, blank values and placeholder mismatches.
- Flag exact English copies and suspicious mixed-language values for review.
- Exercise language switching after initial render and after opening each major
  section; inspect dialogs, error paths, empty states and accessibility names.
- Keep a visible report of coverage by locale and module. Human review remains
  necessary for meaning, scientific terminology, grammar and right-to-left
  presentation.

## Scope

The current primary browser locale catalogue includes English, French, Spanish,
German, Italian, Portuguese, Dutch, Russian, Ukrainian, Arabic, Hebrew, Japanese,
Korean, Chinese and Hindi. Shared UI additions and other locale catalogues must
be included in the same audit rather than being omitted because they are merged
at runtime.

A fallback string is a resilience mechanism, not a translation.
