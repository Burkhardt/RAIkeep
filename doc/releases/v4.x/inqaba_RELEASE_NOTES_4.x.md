# inqaba Release Notes 4.x

## 4.9.0

- Release version: `4.9.0`
- Coordination tag: `v4.9.0`

### Highlights
- Participates in the coordinated 4.9.0 release.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.9.0` line.

---

## 4.8.0

- Release version: `4.8.0`
- Coordination tag: `v4.8.0`

### Highlights
- Participates in the coordinated 4.8.0 release.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.8.0` line.

---

## 4.7.7

- Release version: `4.7.7`
- Coordination tag: `v4.7.7`

### Highlights
- Participates in the coordinated 4.7.7 release.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.7.7` line.

---

## 4.7.6

- Release version: `4.7.6`
- Coordination tag: `v4.7.6`

### Highlights
- `InqConfig` resolves four independent cloud roles (`live_data_cloud`, `live_media_cloud`, `test_data_cloud`, `test_media_cloud`) with `live_cloud` and `test_cloud` retained as API aliases; legacy `TestCloud` is ignored in lookup and validation, and stale `LiveCloud` is ignored when `LiveDataCloud` exists.
- Live data falls back to `LiveCloud` then the first entry in `DefaultCloudOrder`; missing live data raises a `ValueError`.
- Test roles never inherit live providers and default to `None` when absent; invalid active role mappings raise `ValueError`.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.7.6` line.

---

## 4.7.5

- Release version: `4.7.5`
- Coordination tag: `v4.7.5`

### Highlights
- Participates in the coordinated 4.7.5 release.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.7.5` line.

---

## 4.7.4

- Release version: `4.7.4`
- Coordination tag: `v4.7.4`

### Highlights
- inqaba joins the coordinated 4.7.4 release.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.7.4` line.

---

## 4.7.3

- Release version: `4.7.3`
- Coordination tag: `v4.7.3`

### Highlights
- inqaba joins the coordinated 4.7.3 release.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.7.3` line.

---

## 4.7.2

- Release version: `4.7.2`
- Coordination tag: `v4.7.2`

### Highlights
- Align inqaba package metadata and current installation instructions with the coordinated 4.7.2 release.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.7.2` line.

---

## 4.7.1

- Release version: `4.7.1`
- Coordination tag: `v4.7.1`

### Highlights
- Run cloud-dependent tests against the configured test drive without replacing the user's configuration.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.7.1` line.

---

## 4.7.0

- Release version: `4.7.0`
- Coordination tag: `v4.7.0`

### Highlights
- Expose configured live and test cloud roles to Python clients.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.7.0` line.

---

## 4.6.7

- Release version: `4.6.7`
- Coordination tag: `v4.6.7`

### Highlights
- Remove withdrawn signing-application notices and policy links from package documentation. No runtime behavior change.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.6.7` line.

---

## 4.6.6

- Release version: `4.6.6`
- Coordination tag: `v4.6.6`

### Highlights
- Update package documentation; no new runtime behavior.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.6.6` line.

---

## 4.6.5

- Release version: `4.6.5`
- Coordination tag: `v4.6.5`

### Highlights
- Publish inqaba at the coordinated RAIkeep 4.6.5 version.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.6.5` line.

---

## 4.6.4

- Release version: `4.6.4`
- Coordination tag: `v4.6.4`

### Highlights
- First coordinated Python distribution. Provides InqPath, InqRelPath, file wrappers and InqConfig.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.6.4` line.
