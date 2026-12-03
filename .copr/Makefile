spec ?= bottles.spec
outdir ?= $(CURDIR)

.PHONY: srpm
srpm:
	@set -eu; \
	spec_dir=$$(dirname -- "$$(realpath -- "$(spec)")"); \
	if ! command -v spectool >/dev/null || ! command -v rpmbuild >/dev/null; then \
		dnf -y install rpmdevtools rpm-build; \
	fi; \
	work=$$(mktemp -d); \
	trap 'rm -rf -- "$$work"' EXIT; \
	mkdir -p "$$work/SOURCES" "$(outdir)"; \
	cp "$$spec_dir/"*.patch "$$spec_dir/test-bottles-fvs2.py" "$$work/SOURCES/"; \
	spectool -g -C "$$work/SOURCES" "$(spec)"; \
	(cd "$$work/SOURCES" && sha256sum --strict -c "$$spec_dir/sources.sha256"); \
	rpmbuild -bs --nodeps \
		--define "_topdir $$work" \
		--define "_srcrpmdir $$(realpath -- "$(outdir)")" "$(spec)"
