# EthOS Localization Git Manual Operations & Governance Guide

**Version:** 1.0.0  
**Status:** Operational Manual  
**Classification:** Version Control & Release Governance  
**Audience:** Repository Owner / DevOps Lead (Manual Execution Only)  

---

## 1. Operating Model & Ownership

In accordance with strict project rules:
- **Antigravity Role:** Code authoring, technical analysis, file generation, and verification reporting. Antigravity **never** executes any Git commands that mutate repository state (no `git add`, `git commit`, `git checkout`, `git branch`, `git push`, `git pull`, `git merge`, `git rebase`, or `git tag`).
- **Owner Role (Your Responsibility):** You manually inspect, stage, commit, branch, merge, tag, and push all changes across all three repositories.

---

## 2. Current Baseline Repositories Status

As of Phase 3.5 completion, the workspace baseline is:

| Repository | Workspace Path | Active Branch | Baseline Commit | Status |
|---|---|---|---|---|
| **`ethos-localization`** | `/Users/shivvaishnav/Documents/Projects/ethos/ethos-localization` | `main` | `d1d7ba4` | Clean working tree (Phase 3.5 docs uncommitted) |
| **`iosv2`** | `/Users/shivvaishnav/Documents/Projects/ethos/iosv2` | `feature/dynamic-string-translations` | Pre-existing | Untouched by Antigravity |
| **`androidv2`** | `/Users/shivvaishnav/Documents/Projects/ethos/androidv2` | `feature/dynamic-translations-support` | Pre-existing | Untouched by Antigravity |

---

## 3. Recommended Manual Git Procedure for Phase 3.5

Follow these exact steps to review, stage, and commit the Phase 3.5 deliverables in `ethos-localization`:

### Step 1: Navigate to Localization Repository
```bash
cd /Users/shivvaishnav/Documents/Projects/ethos/ethos-localization
```

### Step 2: Inspect Uncommitted Changes
```bash
git status
```
*Expected Output: Shows newly created Phase 3.5 documentation and validation reports under `docs/` and `reports/`.*

### Step 3: Review File Diff
```bash
git diff
```

### Step 4: Stage Phase 3.5 Deliverables
```bash
git add \
  docs/mobile-localization-integration-contract.md \
  docs/ios-localization-integration-plan.md \
  docs/android-localization-integration-plan.md \
  docs/cross-platform-localization-test-matrix.md \
  docs/firebase-manual-operations-guide.md \
  docs/git-manual-operations-guide.md \
  docs/phase-3.5-readiness-audit.md \
  reports/phase-3.5-validation.json
```

### Step 5: Execute Semantic Commit
```bash
git commit -m "docs(plan): complete Phase 3.5 mobile localization integration readiness and planning"
```

### Step 6: Verify Commit History
```bash
git log -n 3 --oneline
```
*Expected output: Your new commit is at `HEAD` directly following commit `d1d7ba4`.*

---

## 4. Branching & Release Strategy for Future Phases

### 4.1 Central Repository (`ethos-localization`)
- **`main` Branch:** Represents the authoritative, audited state of schemas, catalogs, and documentation. All phase milestones are merged here.
- **Tagging Releases:**
  When a localization milestone is approved, tag the release:
  ```bash
  git tag -a v3.5.0 -m "Release v3.5.0: Mobile Integration Readiness & Architecture Contracts"
  ```
- **Pushing to Remote (When Authorized):**
  ```bash
  # Only when you explicitly decide to push to your central remote:
  git push origin main
  git push origin --tags
  ```

### 4.2 Mobile Repositories (`iosv2` & `androidv2`)

When Phase 4 mobile runtime implementation begins, adopt this isolated feature branching workflow:

1. **iOS Feature Branching (`iosv2`):**
   ```bash
   cd /Users/shivvaishnav/Documents/Projects/ethos/iosv2
   # Ensure clean branch based on feature/dynamic-string-translations
   git checkout feature/dynamic-string-translations
   git checkout -b feature/dynamic-localization-provider
   ```
2. **Android Feature Branching (`androidv2`):**
   ```bash
   cd /Users/shivvaishnav/Documents/Projects/ethos/androidv2
   # Ensure clean branch based on feature/dynamic-translations-support
   git checkout feature/dynamic-translations-support
   git checkout -b feature/dynamic-localization-provider
   ```
3. **Commit Granularity:**
   Commit in discrete, reviewable milestones:
   - `feat(localization): add TranslationProvider and LanguageResolver`
   - `feat(localization): add TranslationRepository and TranslationCache`
   - `feat(localization): bridge UI and view helpers`
   - `test(localization): implement cross-platform test matrix`

---

## 5. Security & Secret Protection Checklist

Before executing any `git push` command, perform this safety checklist:

- [ ] Confirm no `.json` service account private keys are tracked (`git status`).
- [ ] Confirm no `.env` or credentials files are staged.
- [ ] Confirm no Firebase API secrets or private tokens exist in commits.
- [ ] Confirm `.gitignore` in `ethos-localization` protects credential directories.
- [ ] Verify that `iosv2` and `androidv2` contain zero unapproved changes.
