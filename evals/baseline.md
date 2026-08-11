# Skill behavior evaluation

## Baseline without `r-graph-gallery`

Date: 2026-08-11

### Scenario 1: Chinese request for a marginal scatterplot

- Found online example #277 and produced plausible `ggExtra` code.
- Could not provide a real local gallery source path because no repository was present.
- Could not execute the exact example because `ggExtra` is not installed.

### Scenario 2: Ridgeline lookup

- Found online example #294 and correctly identified `ggridges` and `ggplot2`.
- Verified the web source, but provided no offline source path or local search workflow.
- Did not execute or render the example.

### Scenario 3: Render an iris marginal scatterplot

- Rendered a valid 1800 x 1500 PNG with base R in an isolated baseline directory.
- Verified online example #277 as inspiration.
- Could not inspect a local gallery source file and replaced the unavailable `ggExtra` composition with a custom implementation.

### Baseline failure pattern

General agents can search the live site and improvise, but they lack a complete offline source tree, deterministic bilingual search, local source citations, and a repeatable example-to-render workflow.

## Post-skill results

Record the same three scenarios here after installation.

