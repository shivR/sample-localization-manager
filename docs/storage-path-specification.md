# EthOS Localization Storage Path and Distribution Specification

**Version:** 1.0.0  
**Status:** Approved  
**Classification:** Distribution Specification  

---

## 1. Storage Architecture Overview

EthOS delivers localized UI bundles to mobile applications using an immutable, versioned object hierarchy hosted on Firebase Cloud Storage and indexed by Firebase Realtime Database.

The storage architecture is designed around three fundamental invariants:

1. **Strict Immutability:** Once an object is uploaded to a versioned path, it is permanently read-only. No updates, overwrites, or deletions are permitted on versioned assets.
2. **Environment Segregation:** Development, staging, and production tiers are strictly isolated by separate Firebase projects (`ethos-dev-cb87f`, `ethos-chat`, `ethosapp-11363`). Redundant environment nesting in paths has been eliminated; each environment manages its own isolated storage bucket and Realtime Database.
3. **No Project IDs in Paths:** Storage object paths are decoupled from cloud project IDs to maintain portable, provider-independent references across environments.

---

## 2. Path Syntax and URI Structure

All versioned distribution bundles conform to the following canonical relative storage path:

```
localization/locales/{locale}/{version}/bundle.json
```

### Path Components

| Component | Format / Pattern | Allowed Values | Example |
|---|---|---|---|
| `localization` | Fixed string | `localization` | `localization` |
| `locales` | Fixed string | `locales` | `locales` |
| `{locale}` | BCP 47 language code | `en`, `id`, `vi`, `th`, `pl` | `th` |
| `{version}` | SemVer (`X.Y.Z`) | Monotonically increasing numbers | `1.0.0` |
| `bundle.json` | Fixed filename | `bundle.json` | `bundle.json` |

### Fully Qualified Storage URIs

Depending on client SDK or HTTP delivery, the canonical path resolves to:

- **Google Cloud Storage URI:**
  `gs://<environment-bucket>/localization/locales/{locale}/{version}/bundle.json`
- **Firebase Storage Public CDN URI:**
  `https://firebasestorage.googleapis.com/v0/b/<environment-bucket>/o/localization%2Flocales%2F{locale}%2F{version}%2Fbundle.json?alt=media`
- **Database Manifest Relative Path:**
  `localization/locales/{locale}/{version}/bundle.json`

---

## 3. Environment Bucket Mapping

| Environment | Purpose | Target Firebase Bucket | Write Access | Read Access |
|---|---|---|---|---|
| **Development** | Integration testing & local dev | `ethos-dev-cb87f.appspot.com` | CI Service Account | App Check + Auth / Dev |
| **Staging** | QA, pre-release, human review | `ethos-chat.appspot.com` | CI / Release Admin | App Check + Auth |
| **Production** | Live end-user application | `ethosapp-11363.appspot.com` | Release Admin (Dual-Control) | App Check + Participant Token |

---

## 4. Object Metadata and HTTP Headers

Every uploaded bundle must be accompanied by explicit object metadata:

```http
Content-Type: application/json; charset=utf-8
Cache-Control: public, max-age=31536000, immutable
Content-Encoding: gzip (optional transport compression)
```

### Custom Storage Metadata Attributes

| Attribute | Format | Description | Example |
|---|---|---|---|
| `x-goog-meta-sha256` | 64-character hex | SHA-256 of the uncompressed bundle | `e03c4ed9...` |
| `x-goog-meta-payload-hash` | 64-character hex | SHA-256 of canonical strings payload | `b5aa283d...` |
| `x-goog-meta-locale` | BCP 47 code | Bundle target locale | `en` |
| `x-goog-meta-version` | SemVer string | Bundle semantic version | `1.0.0` |
| `x-goog-meta-catalog-version` | SemVer string | Master catalog version baseline | `1.0.0` |
| `x-goog-meta-coverage` | Float (0.00-100.00) | Approved translation coverage % | `100.00` |
| `x-goog-meta-publisher` | Identifier string | Publishing actor or CI agent ID | `service-account-ci` |

---

## 5. Checksum and Integrity Verification Protocol

To prevent corrupted, partial, or hijacked bundle deployment:

1. **Generation-Time Calculation:**
   The bundle generator computes two SHA-256 digests:
   - `payload_hash`: Computed over the deterministic JSON string of the sorted key-value pairs in `strings`.
   - `bundle_checksum`: Computed over the entire UTF-8 serialized bundle JSON document.

2. **Upload-Verification Handshake (Read-Back Verification):**
   ```mermaid
   sequenceDiagram
       participant P as Publisher CLI
       participant S as Firebase Storage
       participant M as Firebase Database (Manifest)
       
       P->>P: Calculate local bundle_checksum (SHA-256)
       P->>S: Upload bundle to immutable path
       P->>S: Read back uploaded bundle from Storage
       P->>P: Calculate read_back_checksum
       alt Checksums Match
           P->>M: Activate new version in Manifest
           P->>P: Log release to audit ledger
       else Checksum Mismatch or Read Failure
           P->>P: Abort publishing immediately
           P->>P: Mark release as ABORTED
           Note over M: Manifest remains unchanged pointing to previous valid version
       end
   ```

3. **Client-Side Verification:**
   Before loading a downloaded bundle into the active runtime in-memory table:
   - Mobile app compares the computed SHA-256 of the downloaded bytes against the `checksum` property received from the Database Manifest.
   - If mismatch is detected, download is discarded and the client falls back to the local embedded English bundle.

---

## 6. Immutability Enforcement

- **Firebase Storage Rules:** Storage security rules enforce `resource == null` on upload requests. If an object already exists at `localization/locales/{locale}/{version}/bundle.json`, the write is rejected with `PERMISSION_DENIED` / `403 Forbidden`.
- **Versioning Policy:** Bug fixes, re-translations, or additions require generating a new semantic version (e.g. `1.0.1` or `1.1.0`). Overwriting existing versions is strictly prohibited.
- **Rollback Safety:** Rollbacks update the pointer in the database manifest; they never delete or overwrite the rolled-back version in Cloud Storage.

---

## 7. Migration from Legacy Environment-Nested Paths

Prior architecture iterations nested `{environment}` into storage paths (`localization/{environment}/locales/...`). Because discrete Firebase projects (`ethos-dev-cb87f`, `ethos-chat`, `ethosapp-11363`) provide complete resource segregation, the redundant `{environment}` token has been eliminated.

### Migration Commands for Cloud Buckets (if prior files were manually uploaded)
```bash
# Development (ethos-dev-cb87f)
gsutil -m mv gs://ethos-dev-cb87f.appspot.com/localization/development/locales/* gs://ethos-dev-cb87f.appspot.com/localization/locales/

# Staging (ethos-chat)
gsutil -m mv gs://ethos-chat.appspot.com/localization/staging/locales/* gs://ethos-chat.appspot.com/localization/locales/

# Production (ethosapp-11363)
gsutil -m mv gs://ethosapp-11363.appspot.com/localization/production/locales/* gs://ethosapp-11363.appspot.com/localization/locales/
```
