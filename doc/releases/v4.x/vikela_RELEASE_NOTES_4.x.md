# vikela Release Notes 4.x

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
- vikela static analyzer now flags RAI011 when detaching previews via `pit.preview(...)` or `pit.get_without(...)` and resubmitting them to `pit.add`, including extracting an item from an indexed collection preview.
- Analyzer treats `preview` as returning a detached collection and `get_without` as returning a detached value, while `collection.values()` passes the receiver through unchanged.
- Version bumped to `4.8.0` in `vikela/__version__` and `pyproject.toml`, with launch-in-lockstep test updated accordingly.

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
- Participates in the coordinated 4.7.6 release.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.7.6` line.

---

## 4.7.5

- Release version: `4.7.5`
- Coordination tag: `v4.7.5`

### Highlights
- RAI011 detects Python subprocess callers that read a whole pit record, edit it and resubmit it to add.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.7.5` line.

---

## 4.7.4

- Release version: `4.7.4`
- Coordination tag: `v4.7.4`

### Highlights
- vikela joins the coordinated 4.7.4 release.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.7.4` line.

---

## 4.7.3

- Release version: `4.7.3`
- Coordination tag: `v4.7.3`

### Highlights
- vikela joins the coordinated 4.7.3 release.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.7.3` line.

---

## 4.7.2

- Release version: `4.7.2`
- Coordination tag: `v4.7.2`

### Highlights
- Align vikela package metadata and current installation instructions with the coordinated 4.7.2 release.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.7.2` line.

---

## 4.7.1

- Release version: `4.7.1`
- Coordination tag: `v4.7.1`

### Highlights
- Add RAI021, RAI022 and RAI023 to detect recognizable configuration substitutions, temporary Pit locations and invalid Pit path arguments.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.7.1` line.

---

## 4.7.0

- Release version: `4.7.0`
- Coordination tag: `v4.7.0`

### Highlights
- Recognize Umgodi objects in Python mutation checks.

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
- Publish vikela at the coordinated RAIkeep 4.6.5 version.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.6.5` line.

---

## 4.6.4

- Release version: `4.6.4`
- Coordination tag: `v4.6.4`

### Highlights
- Aligns the optional Python mutation guardrails with the 4.6.4 package set.

### Coordinated Dependencies
- Aligned with RAIkeep synchronized `4.6.4` line.
