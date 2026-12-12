---
name: seo-programmatic-architecture
description: "Programmatic SEO: scalable data-driven templates, directories, product/category and comparison pages. Use when designing them; not for manually authoring one blog post."
---

# seo-programmatic-architecture

Apply the [shared execution and delivery guide](references/quality-gates.md) first.

## Project context

Identify the entity type, dataset constraints and what makes each page useful. Select the rendering approach that meets indexability, accessibility and performance needs.

## Purpose
Ship useful unique pages with sound data provenance and index strategy, not mass-produced doorway content.

## Workflow
1. Validate dataset rights, unique entity IDs, freshness, search intent and value that differs meaningfully by page.
2. Design URL taxonomy, index/noindex, canonical deduplication, sitemaps and internal links.
3. In planning or audit mode, propose a small pilot. When implementation is authorized, build a small accessible pilot using a rendering approach that meets indexing needs with real data, clear provenance and stable pagination.
4. Define safeguards against thin pages, missing fields, changing source data, stale URLs and faceted index explosion; measure pilot outcomes before scaling.

## Acceptance evidence

Before scaling an approved pilot, exercise empty, duplicate and retired entity fixtures. Define the quality threshold and supported redirect or removal behavior in the URL lifecycle. Use these as acceptance criteria without generating pages in audit mode.

## Deliverables
Use the shared report. Data/URL contracts, template sketch, indexing rules, pilot evidence, freshness plan, data-quality thresholds and rollback.

## Special safeguard
Never auto-publish thousands of spun or empty pages or present unverified prices as live.

## Activation boundary and worked pattern
- **Use for:** Task: create a reliable category URL system for a catalog.
- **Do not use for:** Not this task: write a one-off editorial article.
- Load [worked scenario](references/worked-scenario.md) only when the task needs the domain-specific example.
