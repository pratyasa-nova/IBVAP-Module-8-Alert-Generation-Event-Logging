# IBVAP — Rules of Engineering

These rules exist to keep the system explainable, auditable, and safe to operate in a
security-critical, human-rights-sensitive context. Every rule here has a reason; don't
delete a rule without understanding why it was there.

---

## 1. What to Use

- **Detection:** Ultralytics YOLO26 (or YOLO11 as a stable fallback) — behind an internal
  interface, never called directly from business logic.
- **Tracking:** ByteTrack as default; BoT-SORT+ReID only where occlusion/identity
  persistence genuinely requires it, and only on hardware that can afford it.
- **Face recognition:** embedding + similarity search (InsightFace/ArcFace), never a
  closed-set classifier — the enrolled population changes over time.
- **ANPR:** two-stage plate-detect → OCR (PaddleOCR/EasyOCR), not a single end-to-end
  black box — two stages are easier to debug and retrain independently.
- **Geofencing:** PostGIS for storage, homography calibration for geo-space fences, all
  fence data versioned and timestamped.
- **Video pipeline:** GStreamer/DeepStream for NVIDIA hardware, standard RTSP/ONVIF for
  camera compatibility.
- **All AI outputs:** carry a confidence score and model version at the point of creation
  — never log a bare "match" or "detection" without both.

## 2. What to Avoid

- **No single-vendor camera lock-in.** Build against RTSP/ONVIF standards, not a
  particular camera manufacturer's SDK.
- **No proprietary black-box models without provenance.** If you can't say what a model
  was trained on and how it was evaluated, don't ship it in a security-critical path.
- **No cloud-only design.** Remote BOPs may have no reliable uplink — every core capability
  (detection, tracking, fence check, local alert) must work fully offline at the edge.
- **No hardcoded geofence coordinates or thresholds anywhere in code.** They belong in the
  database, editable by an authorized operator.
- **No trusting a camera's calibration indefinitely.** Fences must be periodically
  re-validated against reference points; a moved, bumped, or tampered camera should have
  its geofences flagged "unverified" until recalibrated, not keep enforcing a fence that
  no longer matches reality.
- **No storing raw biometric data (face images/embeddings) without encryption at rest and
  a defined retention/deletion policy.** This is non-negotiable for a system that may
  later touch a national ID database.
- **No merging the "detection" and "action" steps.** A model output is a suggestion for a
  human, not a trigger for an automated response.
- **No silent model swaps in production.** Any model version change goes through the
  registry and evaluation step in `ml/evaluation/`, with a logged before/after benchmark.
- **Don't over-engineer suspicious-activity detection early.** Rule-based, explainable
  logic first; only reach for learned behavioral models once the rule-based version is
  proven insufficient — a border security review will ask "why did it flag this," and
  "the model decided" is not an acceptable answer at MVP stage.
- **Never let a single posture or kinematic parameter trigger a high/critical alert alone.**
  Posture cues (crouching, crawling) have the highest false-positive rate in the system —
  they must combine with proximity/temporal signals in a composite rule. See
  `PARAMETERS.md` §0 and §8.

## 3. Libraries & Dependencies

- Pin every model and inference library version explicitly — no floating `latest` tags in
  production configs, especially for anything running unattended at a remote site.
- Prefer actively maintained, widely-audited open-source libraries (Ultralytics, PaddleOCR,
  InsightFace, GStreamer, PostGIS) over niche or unmaintained packages.
- Any new dependency touching the face-match or enrollment path requires a documented
  license and data-handling review before merge — this code path is the most sensitive in
  the system.
- Keep edge and central dependency sets separate (`edge/requirements.txt` vs
  `services/requirements.txt`) — edge nodes should carry the minimum footprint that runs.

## 4. Error Handling

- **Camera disconnects are expected, not exceptional.** Every ingestion adapter must
  auto-reconnect with backoff and mark the camera "degraded" in the dashboard rather than
  crashing the pipeline for other cameras.
- **Inference failure must degrade, not cascade.** If the detector fails on a frame, log
  and skip — don't take down the tracker or the fence-check for that camera's other
  frames.
- **Never fail silently on a security-relevant path.** A face-match service outage or an
  ANPR service outage must raise a system-health alert, not just stop producing matches
  quietly.
- **All service-to-service calls need timeouts and circuit breakers** — a slow face-match
  service should not stall the detection pipeline for cameras that don't need face
  matching.
- **Store-and-forward, don't drop, on network loss** for events generated at the edge
  during an outage; reconcile order-of-arrival once connectivity returns.

## 5. Boundaries of AI (Non-Negotiable)

- **Human-in-the-loop for every consequential decision.** The system flags and alerts; it
  never autonomously blocks, engages, or escalates. This is a boundary, not a
  configuration option.
- **Face and ANPR matches are candidates, not verdicts.** Present the match with its
  confidence score and require explicit human confirmation before any downstream action
  (dispatch, logging as a confirmed incident, etc.) is recorded as "confirmed."
- **No use of the platform to profile individuals by protected characteristics.** Detection
  and tracking are scoped to defined geofenced areas and defined behaviors (intrusion,
  unregistered vehicle, loitering) — not general population surveillance.
- **Known accuracy limits must be visible to operators**, not buried in a config file —
  e.g. the dashboard should indicate when night-mode/IR detection is running with lower
  confidence than daytime detection, so operators calibrate their trust accordingly.
- **Behavioral alert thresholds are per-zone and field-tuned, never global assumptions.**
  What counts as suspicious near a farming trail is different from an official crossing —
  see `PARAMETERS.md` for the full parameter set, defaults, and the shadow-mode tuning
  process before any threshold goes live for real alerting.
- **Data retention limits are enforced in code**, not left to policy documents alone —
  snapshots/clips and non-matched face embeddings should auto-expire per the policy set in
  Phase 1.
- **Any future integration with a national ID database (Aadhaar) is a legal/compliance
  gate, not just an engineering task** — it does not happen without the appropriate
  authorization and data-sharing agreement in place first.

## 6. General Rules

- Every model-facing module gets an integration test with a small labeled sample set —
  "it compiles" is not "it works."
- Every geofence and alert-rule change made through the UI is logged with who made it and
  when — this is an audit trail, not just a config.
- Documentation lives next to the code it describes (`docs/` at repo root for
  system-level docs, module-level READMEs for component-level detail).
- Design for offline-first, sync-when-available — never assume the central server is
  reachable.
- Redundancy where it's cheap: local edge buffering, health-check heartbeats, and
  degraded-mode operation are not optional extras, they're baseline requirements for a
  remote border deployment.
- Every phase (see `PHASES.md`) ends with a working, demoable increment — no phase is
  "done" if it only exists as unintegrated code.
