# EthOS Firebase Localization Manual Operations & Deployment Guide

**Version:** 1.0.0  
**Status:** Operational Manual  
**Classification:** Infrastructure & DevOps Guide  
**Audience:** System Administrator / DevOps Lead (Manual Execution Only)  

---

## 1. Operating Model & Responsibility Declaration

In accordance with project governance:
- **Antigravity Role:** Architecture design, technical documentation, local validation, and non-destructive script authoring. Antigravity **never** accesses live Firebase services, deploys rules, alters console settings, or creates cloud credentials.
- **Administrator Role (Your Responsibility):** You manually execute all Firebase commands, manage Firebase Console settings, provision IAM credentials, deploy security rules, and promote releases.

---

## 2. Environment Setup & Configuration Matrix

EthOS operates across three strictly isolated environments.

| Parameter | Development | Staging | Production | Verification Source |
|---|---|---|---|---|
| **Purpose** | Pipeline integration & test | Pre-release QA & linguist review | Live end-user delivery | Architectural Spec |
| **Firebase Project ID** | `ethos-dev-cb87f` | `ethos-chat` | `ethosapp-11363` | Verified in Android `google-services.json` & iOS `GoogleService-Info.plist` |
| **Storage Bucket** | `ethos-dev-cb87f.appspot.com` | `ethos-chat.appspot.com` | `ethosapp-11363.appspot.com` | Verified in Android configs |
| **Database URL** | `https://ethos-dev-cb87f.firebaseio.com` | `https://ethos-chat.firebaseio.com` | `https://ethosapp-11363.firebaseio.com` | Verified in Android configs |
| **Storage Root Path** | `localization/locales/` | `localization/locales/` | `localization/locales/` | Local Storage Spec |
| **Database Root Path** | `/localization` | `/localization` | `/localization` | Local Manifest Spec |
| **App Check Enforcement** | Optional (Monitor Mode) | Enforced (DeviceCheck / Play Integrity) | Strictly Enforced | Requires Confirmation in Console |
| **IAM Publishing Scope** | CI Publisher Service Account | Release Admin | Release Admin (Dual Sign-off) | Requires Cloud IAM Provisioning |

---

## 3. Security Configuration & IAM Setup

### 3.1 Service Account & Least-Privilege IAM Provisioning
To enable automated CI/CD publishing without embedding permanent root credentials:

1. **Create Service Account in Google Cloud Console:**
   - Navigate to **IAM & Admin > Service Accounts** in the target Firebase project.
   - Create Service Account: `ethos-localization-publisher@{PROJECT_ID}.iam.gserviceaccount.com`.
2. **Grant Least-Privilege Roles:**
   - **Cloud Storage:** Grant `roles/storage.objectCreator` and `roles/storage.objectViewer` scoped solely to the target bucket. (Do **not** grant `roles/storage.admin`).
   - **Firebase Realtime Database:** Grant `roles/firebasedatabase.admin` (or assign custom role restricting write access to `/localization`).
3. **Workload Identity Federation (Recommended):**
   - Configure GitHub Actions or GitLab CI Workload Identity Federation so no private service account keys (`.json`) are downloaded or stored.
   - If JSON keys must be used in secure CI secrets, **never commit the key file to any Git repository**.

### 3.2 Firebase App Check Registration
1. In the Firebase Console, navigate to **App Check**.
2. **iOS Registration:**
   - Register the iOS bundle identifier (`com.pcg.EthOSApp`).
   - Select **DeviceCheck** or **App Attest**.
   - Upload your Apple Developer Private Key (`.p8`) and Team ID.
3. **Android Registration:**
   - Register the Android package name (`com.pcg.ethos`).
   - Add SHA-256 fingerprint from your release signing key.
   - Select **Play Integrity** as the attestation provider.
4. **Service Enforcement:**
   - Enable App Check enforcement for **Cloud Storage** and **Realtime Database**.
   - Keep in **Monitoring Mode** for 48 hours to inspect legitimate traffic before switching to **Enforced**.

---

## 4. Manual Deployment Procedures

All deployment commands must be executed by you in your authenticated terminal session from the `ethos-localization` repository directory.

```bash
cd /Users/shivvaishnav/Documents/Projects/ethos/ethos-localization
```

---

### Step 1: Select Target Firebase Project

> [!WARNING]
> Always verify the active Firebase project alias before deploying rules to prevent accidental overwrites of staging or production!

```bash
# Check current project alias
firebase projects:list

# Switch to target environment project
# For Development:
firebase use ethos-dev-cb87f

# For Staging:
firebase use ethos-chat

# For Production:
firebase use ethosapp-11363
```

---

### Step 2: Deploy Realtime Database Security Rules

- **Target File:** `database.rules.json`
- **Impact:** Enforces authenticated client reads and restricts manifest writes to publisher tokens.

```bash
# Deploy Database rules to active project
firebase deploy --only database
```

**Expected Console Output:**
```
✔  database: rules for https://<project-id>.firebaseio.com published successfully
✔  Deploy complete!
```

---

### Step 3: Deploy Cloud Storage Security Rules

- **Target File:** `storage.rules`
- **Impact:** Enforces bundle immutability (`resource == null`), authenticated reads, and strict size/MIME limits.

```bash
# Deploy Storage rules to active project
firebase deploy --only storage
```

**Expected Console Output:**
```
✔  storage: rules file storage.rules released successfully
✔  Deploy complete!
```

---

### Step 4: Deploy Cloud Firestore Security Rules (If Applicable)

- **Target File:** `firestore.rules`
- **Impact:** Gates Firestore localization collections with schema bounds and RBAC.

```bash
# Deploy Firestore rules to active project
firebase deploy --only firestore:rules
```

**Expected Console Output:**
```
✔  firestore: rules file firestore.rules released successfully
✔  Deploy complete!
```

---

### Step 5: Verify Security Rules in Live Project

Execute these manual validation checks to confirm access controls:

1. **Verify Authenticated Read (Expected: Success):**
   Using a participant test token or the Firebase Console Database viewer, navigate to:
   `https://<project-id>.firebaseio.com/localization.json`
   Confirm the manifest JSON document is returned.
2. **Verify Unauthenticated Read (Expected: Denied):**
   Execute a curl request without an auth token:
   ```bash
   curl -i "https://<project-id>.firebaseio.com/localization.json"
   # Expected HTTP response: 401 Unauthorized / {"error": "Permission denied"}
   ```
3. **Verify Client Write Denial (Expected: Denied):**
   Attempt to write to the manifest using a standard client token:
   ```bash
   curl -i -X PUT "https://<project-id>.firebaseio.com/localization/test.json" \
        -d '{"malicious": "data"}'
   # Expected HTTP response: 401 Unauthorized / Permission denied
   ```
4. **Verify Storage Immutability (Expected: Overwrite Denied):**
   Attempt to upload a file with the same path as an existing version:
   Confirm Cloud Storage returns `403 Forbidden` / `resource already exists`.

---

### Step 6: Perform a Controlled Release Promotion

When promoting an approved release bundle from local staging to Firebase:

1. **Dry-Run Compilation & Verification:**
   ```bash
   python3 scripts/publish/firebase_publisher.py \
       --locale all \
       --version 1.0.0 \
       --environment development \
       --dry-run
   ```
2. **Generate and Verify Local Staging Bundles:**
   ```bash
   python3 scripts/publish/firebase_publisher.py \
       --locale all \
       --version 1.0.0 \
       --environment development \
       --actor "admin_user"
   ```
3. **Upload to Cloud Storage Bucket (Manual Cloud Upload):**
   Upload the verified bundle files from `translation-store/releases/{env}/storage/` to the target bucket using `gsutil` or Google Cloud Console:
   ```bash
   # Example upload using gsutil (authenticated as your Google Cloud identity)
   gsutil -m cp -r \
       translation-store/releases/development/storage/localization/locales \
       gs://ethos-dev-cb87f.appspot.com/localization/
   ```
4. **Apply Cache-Control Metadata:**
   ```bash
   gsutil -m setmeta -h "Cache-Control:public, max-age=31536000, immutable" \
       "gs://ethos-dev-cb87f.appspot.com/localization/locales/**/bundle.json"
   ```
5. **Update Live Database Manifest:**
   Import or update the verified manifest JSON (`translation-store/releases/{env}/manifest.json`) at `/localization` in the Firebase Realtime Database.

---

### Step 7: Performing a Safe Rollback

If a release must be rolled back:

1. **Execute Rollback Tool Locally:**
   ```bash
   python3 scripts/publish/rollback_locale.py \
       --locale en \
       --to-version 1.0.0 \
       --environment development \
       --reason "Emergency rollback due to UI regression in 1.0.1" \
       --actor "admin_user"
   ```
2. **Push Updated Manifest to Database:**
   Update the single locale entry under `/localization/locales/{locale}` in the Realtime Database to point to the prior version.
3. **Preserve Storage Objects:**
   **Do not delete the rolled-back bundle file from Cloud Storage**. Existing clients may still hold cached references.

---

### Step 8: Cloud Migration Guide (If Previous Environment-Nested Paths Were Uploaded)

If any bundles were uploaded to cloud storage under the legacy path `localization/{environment}/locales/...`, perform the following one-time migrations:

```bash
# 1. Cloud Storage Object Move:
# Development
gsutil -m mv gs://ethos-dev-cb87f.appspot.com/localization/development/locales/* gs://ethos-dev-cb87f.appspot.com/localization/locales/

# Staging
gsutil -m mv gs://ethos-chat.appspot.com/localization/staging/locales/* gs://ethos-chat.appspot.com/localization/locales/

# Production
gsutil -m mv gs://ethosapp-11363.appspot.com/localization/production/locales/* gs://ethosapp-11363.appspot.com/localization/locales/

# 2. Realtime Database Manifest Relocation:
# Export data from /localization/{environment} and import to /localization
# Then delete legacy /localization/{environment} path once clients are updated.
```

---

## 5. Operations Verification Checklist & Evidence Log

Capture the following evidence after completing manual operations:

- [ ] **Project Selection:** Output of `firebase use` matches target environment.
- [ ] **Rules Compilation:** Zero CEL or syntax errors reported during `firebase deploy`.
- [ ] **Database Rules Status:** Active rules in Firebase Console match `database.rules.json`.
- [ ] **Storage Rules Status:** Active rules in Firebase Console match `storage.rules`.
- [ ] **App Check Status:** Mobile platforms registered and enforcement monitored.
- [ ] **Read-Back Checksum:** Computed SHA-256 matches manifest entry for all uploaded bundles.
- [ ] **Audit Trail Entry:** Event recorded in `translation-store/releases/history.json`.
