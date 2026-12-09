.PHONY: help core images promote security halt rollout rollback status install clean test test-fast lint lint-fix format format-check \
        typecheck check ci agent-build bump bump-patch bump-minor bump-major

.DEFAULT_GOAL := help

UV     := uv
RUFF   := ruff
PYTEST := pytest

AGENT_SPEC   := dooservice-agent.spec
AGENT_BINARY := dist/dooservice-agent

GREEN  := \033[0;32m
YELLOW := \033[1;33m
CYAN   := \033[0;36m
RED    := \033[0;31m
NC     := \033[0m

CURRENT_CORE    = $(shell grep -m1 'github.com/dooservice/core' pyproject.toml | sed 's/.*tag = "//;s/".*//')
CURRENT_VERSION = $(shell grep '^version' pyproject.toml | sed 's/version = "//;s/"//')

help:
	@echo "$(GREEN)dooservice agent — Development Commands$(NC)\n"
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / \
	    {printf "  $(YELLOW)%-18s$(NC) %s\n", $$1, $$2}' $(MAKEFILE_LIST)
	@echo "\n$(CYAN)Current version: $(CURRENT_VERSION) · core $(CURRENT_CORE)$(NC)"

install: ## Install dependencies and pre-commit hooks
	$(UV) sync
	$(UV) run pre-commit install

clean: ## Remove build artifacts and caches
	rm -rf build/ dist/ .pytest_cache/ .ruff_cache/ .mypy_cache/
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true

test: ## Run all tests
	$(UV) run $(PYTEST) -q -n auto

test-fast: ## Run tests, stop on first failure
	$(UV) run $(PYTEST) -x --tb=short || [ $$? -eq 5 ]

lint: ## Run ruff linter
	$(UV) run $(RUFF) check src tests scripts

lint-fix: ## Auto-fix lint issues
	$(UV) run $(RUFF) check --fix src tests scripts

format: ## Format code
	$(UV) run $(RUFF) format src tests scripts

format-check: ## Check formatting without changes
	$(UV) run $(RUFF) format --check src tests scripts

typecheck: ## Run basedpyright
	$(UV) run basedpyright src tests scripts

check: lint format-check typecheck test ## Everything CI runs before a release

ci: install check ## Full CI pipeline locally

agent-build: ## Compile standalone binary via PyInstaller
	$(UV) run pyinstaller --clean --noconfirm $(AGENT_SPEC)
	@echo "$(GREEN)Binary: $(AGENT_BINARY)$(NC)"

core: ## Move every core package to one tag and lock: make core VERSION=3.17.0
	@[ "$(VERSION)" != "" ] || { echo "$(RED)Set VERSION: make core VERSION=3.17.0$(NC)"; exit 1; }
	@git ls-remote --exit-code --tags https://github.com/dooservice/core "refs/tags/$(VERSION)" >/dev/null || { \
	    echo "$(RED)Core $(VERSION) is not tagged; release it first$(NC)"; exit 1; }
	@sed -i '/github.com\/dooservice\/core/s/tag = "[^"]*"/tag = "$(VERSION)"/' pyproject.toml
	@$(UV) lock -q
	@echo "$(GREEN)✓ Core $(CURRENT_CORE) → $(VERSION) in pyproject.toml and uv.lock$(NC)"

bump-patch: ## Bump patch version (1.0.0 → 1.0.1) and release
	@CURRENT=$(CURRENT_VERSION) ; \
	 MAJOR=$$(echo $$CURRENT | cut -d. -f1) ; \
	 MINOR=$$(echo $$CURRENT | cut -d. -f2) ; \
	 PATCH=$$(echo $$CURRENT | cut -d. -f3) ; \
	 NEW="$$MAJOR.$$MINOR.$$((PATCH+1))" ; \
	 echo "$(CYAN)Bumping $$CURRENT → $$NEW$(NC)" ; \
	 $(MAKE) bump VERSION=$$NEW

bump-minor: ## Bump minor version (1.0.0 → 1.1.0) and release
	@CURRENT=$(CURRENT_VERSION) ; \
	 MAJOR=$$(echo $$CURRENT | cut -d. -f1) ; \
	 MINOR=$$(echo $$CURRENT | cut -d. -f2) ; \
	 NEW="$$MAJOR.$$((MINOR+1)).0" ; \
	 echo "$(CYAN)Bumping $$CURRENT → $$NEW$(NC)" ; \
	 $(MAKE) bump VERSION=$$NEW

bump-major: ## Bump major version (1.0.0 → 2.0.0) and release
	@CURRENT=$(CURRENT_VERSION) ; \
	 MAJOR=$$(echo $$CURRENT | cut -d. -f1) ; \
	 NEW="$$((MAJOR+1)).0.0" ; \
	 echo "$(CYAN)Bumping $$CURRENT → $$NEW$(NC)" ; \
	 $(MAKE) bump VERSION=$$NEW

bump: ## Release a specific version: make bump VERSION=1.2.0
	@[ "$(VERSION)" != "" ] || { echo "$(RED)Set VERSION: make bump VERSION=1.2.0$(NC)"; exit 1; }
	@grep -q "## \[$(VERSION)\]" CHANGELOG.md || { \
	    echo "$(RED)Add ## [$(VERSION)] section to CHANGELOG.md before releasing$(NC)"; exit 1; }
	@cd scripts && uv run --frozen python release_notes.py $(VERSION) || { \
	    echo "$(RED)Add the notes of $(VERSION) to RELEASE_NOTES.md, a line per change in each language$(NC)"; exit 1; }
	@git fetch -q origin main
	@[ -z "$$(git rev-list origin/main..HEAD)" ] || { \
	    echo "$(RED)Local branch is ahead of origin/main; a release must add nothing but its own bump:$(NC)" ; \
	    git log --oneline origin/main..HEAD ; \
	    echo "$(RED)Push or drop those commits, then release.$(NC)" ; exit 1 ; }
	@git diff --quiet -- . ':!pyproject.toml' && git diff --cached --quiet -- . ':!pyproject.toml' || { \
	    echo "$(RED)There are changes that are not committed; the tag would build without them:$(NC)" ; \
	    git status --short -- . ':!pyproject.toml' ; \
	    echo "$(RED)Commit and push them, then release.$(NC)" ; exit 1 ; }
	sed -i 's/^version = .*/version = "$(VERSION)"/' pyproject.toml
	$(UV) lock -q
	git add pyproject.toml uv.lock
	git diff --cached --quiet || git commit -m "chore: bump agent to $(VERSION)"
	git tag $(VERSION)
	git push origin HEAD:main
	git push origin $(VERSION)
	@echo "$(GREEN)✓ Agent v$(VERSION) tagged — CI will build and publish the binary$(NC)"

images: ## A new platform with the images of platform.toml, in canary: make images
	gh workflow run platform.yml --repo dooservice/agent -f action=images
	@echo "$(GREEN)✓ Pinning the images of platform.toml — the new platform starts in canary$(NC)"

promote: ## Move the platform to a ring without waiting: make promote RING=early|stable
	@case "$(RING)" in canary|early|stable) ;; *) echo "$(RED)Set RING: canary, early or stable$(NC)"; exit 1;; esac
	gh workflow run platform.yml --repo dooservice/agent -f action=promote -f ring=$(RING)
	@echo "$(GREEN)✓ Promoting the platform to $(RING) — servers pick it up within the hour$(NC)"

security: ## A security fix: to everybody now, nobody below this agent: make security
	gh workflow run platform.yml --repo dooservice/agent -f action=security
	@echo "$(YELLOW)✓ Sending the platform to everybody now — within the hour, without waiting for windows$(NC)"

halt: ## Stop the platform where it is: make halt
	gh workflow run platform.yml --repo dooservice/agent -f action=halt
	@echo "$(YELLOW)✓ Halting the platform — it goes on only with make promote$(NC)"

rollback: ## Back to the images of an earlier platform: make rollback PLATFORM=2026.10.2
	@[ "$(PLATFORM)" != "" ] || { echo "$(RED)Set PLATFORM: make rollback PLATFORM=2026.10.2$(NC)"; exit 1; }
	gh workflow run platform.yml --repo dooservice/agent -f action=rollback -f platform=$(PLATFORM)
	@echo "$(YELLOW)✓ Going back to the images of $(PLATFORM) — servers take them within the hour$(NC)"

rollout: ## Run the hourly rollout now: make rollout
	gh workflow run rollout.yml --repo dooservice/agent

status: ## Where the published platform is: make status
	@cd scripts && $(UV) run --frozen python platform_status.py
