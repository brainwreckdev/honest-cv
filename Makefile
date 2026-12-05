# Build the CV. Fonts are bundled in fonts/ so the build is reproducible offline.
cv:
	./build.sh

watch:
	mkdir -p build
	typst watch --font-path fonts --ignore-system-fonts cv.typ build/cv.pdf

# Checks of the template and of the scripts the skills use.
test:
	@if [ -f tests/test_template.py ]; then python3 tests/test_template.py && python3 tests/test_mutations.py; else echo "tests/ belongs to the template; a CV made from it has nothing to run here."; fi

.PHONY: cv watch test
