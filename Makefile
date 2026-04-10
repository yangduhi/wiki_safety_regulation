.PHONY: frontmatter links provenance boundaries index operations-index lint verify

frontmatter:
	python harness/scripts/check_frontmatter.py --project-root .

links:
	python harness/scripts/check_wikilinks.py --project-root .

provenance:
	python harness/scripts/check_provenance.py --project-root .

boundaries:
	python harness/scripts/check_layer_boundaries.py --project-root .

index:
	python harness/scripts/build_index.py --project-root .

operations-index:
	python harness/scripts/build_operations_index.py --project-root .

lint: frontmatter links provenance boundaries

verify: lint index operations-index
