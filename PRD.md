# IBVAP — Intelligent Border Video Analytics Platform
## Product Requirements Document (PRD)

**Status:** Draft for review
**Related docs:** `ARCHITECTURE.md`, `PHASES.md`, `RULES.md`, `PARAMETERS.md`

---

## 1. Problem Statement

Border security forces operate large numbers of CCTV cameras at Border Out Posts (BOPs),
check posts, and border roads, but conventional CCTV only records and displays — it does
not detect, recognize, or alert. Getting those capabilities today means buying dedicated
FRS/ANPR/smart-camera hardware, which is expensive and hard to deploy at scale across
remote, low-connectivity border terrain. Meanwhile, human operators cannot continuously
and reliably watch dozens of feeds for hours at a stretch — fatigue, not lack of footage,
is the actual failure mode of today's system.

**IBVAP's job:** convert the video that already exists, from cameras that already exist,
into structured, actionable alerts — without requiring new camera hardware.

---

## 2. Goals

| Goal | Why it matters |
|---|---|
| Detect and track humans and vehicles in real time | Core situational awareness — everything else builds on this |
| Match detected faces against an enrolled watchlist | Turns "a person" into "a person of interest," with human confirmation |
| Read and cross-check vehicle plates against a registered list | Flags unregistered vehicles crossing defined zones automatically |
| Let operators define and edit virtual fences without a redeploy | The threat picture at a border changes faster than a software release cycle |
| Flag suspicious behavior and night-time movement | Extends coverage beyond simple line-crossing to pattern-based risk |
| Deliver alerts with evidence to the right place fast | An alert with no snapshot/clip is not actionable |
| Run on existing CCTV infrastructure, at existing camera counts | Cost and deployability were the original blockers this replaces |

### Non-Goals (explicitly out of scope)

- The platform does **not** perform any autonomous response action (no automated
  barriers, weapons systems, or vehicle immobilization). It is a detection and alerting
  layer only.
- The platform does **not** ship with a pre-built Aadhaar integration. It is designed so
  that integration is *possible later*, gated on legal/compliance authorization — it is
  not part of the MVP and not assumed to exist during development.
- The platform does **not** replace human decision-making on any confirmed incident. It
  surfaces information; a human decides what happens next.
- The platform is not a general-purpose public-space surveillance product. Its detection
  and alerting logic is scoped to defined geofenced zones tied to border security
  operations.

---

## 3. Users & Personas

| Persona | Needs |
|---|---|
| **BOP sentry / camera operator** | A live dashboard that surfaces what matters (alerts) instead of requiring them to watch every tile constantly |
| **Control room supervisor** | Ability to review, confirm, or dismiss alerts; approve geofence changes; see system health across all cameras in their sector |
| **Field commander / HQ** | Aggregated situational view across multiple BOPs; integration with existing command-and-control (C2) systems |
| **System administrator** | Camera onboarding, model version management, user roles/permissions, audit log access |
| **(Future) Enrollment authority** | Manages the watchlist database used for face matching, under its own access controls |

---

## 4. Functional Requirements

Numbered `FR-x`, grouped by capability. "Shall" = mandatory for MVP; "should" = target,
can slip to a later phase without blocking release.

### 4.1 Ingestion
- **FR-1:** The system shall ingest live video from standard RTSP/ONVIF IP cameras without
  requiring camera firmware changes.
- **FR-2:** The system shall detect and surface camera stream loss within a defined time
  window (e.g. 30 seconds) and auto-attempt reconnection.
- **FR-3:** The system shall continue operating on all other cameras when one camera or
  edge node fails.

### 4.2 Detection & Tracking
- **FR-4:** The system shall detect humans and vehicles in real time on live video streams.
- **FR-5:** The system shall assign a persistent track ID to each detected human/vehicle
  for the duration it remains in frame or reasonably re-enters frame.
- **FR-6:** The system shall classify detected vehicles into broad categories (e.g. car,
  truck, two-wheeler, other).
- **FR-7:** The system should maintain a stable identity across brief occlusion (e.g. a
  person passing behind an obstacle for a few seconds).

### 4.3 Face Recognition
- **FR-8:** The system shall detect faces in video where resolution/angle permits.
- **FR-9:** The system shall compare detected faces against an enrolled watchlist database
  and return ranked candidate matches with a confidence score.
- **FR-10:** The system shall never present a face match as a confirmed identity — it is
  always a candidate requiring human review.
- **FR-11:** The system shall support adding/removing/updating enrolled records through an
  authorized workflow, independent of any specific detection event.
- **FR-12 (future-gated):** The system's face-matching interface shall be designed so a
  future authorized data source (e.g. a national ID database) can be substituted without
  redesigning the matching pipeline — this does not imply such integration exists or is
  authorized today.

### 4.4 ANPR
- **FR-13:** The system shall detect and read vehicle license plates from video where
  resolution/angle permits.
- **FR-14:** The system shall cross-check read plates against a registered-vehicle list.
- **FR-15:** When an unregistered vehicle crosses a defined geofence, the system shall
  capture snapshots and raise an alert on the dashboard.

### 4.5 Geofencing
- **FR-16:** The system shall allow an authorized operator to create, edit, schedule, and
  retire virtual fence zones through a map-based UI, with no code change or redeploy.
- **FR-17:** The system shall support both per-camera (pixel-space) and multi-camera
  (geo-space, calibrated) fence definitions.
- **FR-18:** The system shall support per-zone configuration: severity level, active time
  window (e.g. night-only), and the event types that trigger it.
- **FR-19:** A geofence change made in the UI shall take effect at the relevant edge
  node(s) within a defined time budget (e.g. under 10 seconds) without a service restart.
- **FR-20:** The system shall version every geofence change with who made it and when.
- **FR-21 (should):** Geofence changes above a defined severity should support an optional
  second-person approval step before going live.
- **FR-21A:** The system shall periodically re-validate each camera's calibration against
  known reference points and flag the geofences tied to that camera as "unverified" if it
  has likely moved, been tampered with, or reset — rather than continuing to enforce a
  fence that no longer matches the camera's actual field of view.

### 4.6 Behavioral & Night-Time Detection
- **FR-22:** The system shall flag intrusion events (any detected human/vehicle entering a
  restricted geofence).
- **FR-23:** The system shall flag rule-based suspicious activity using a configurable,
  per-zone parameter set — proximity bands, dwell/loiter time, approach vector, kinematic
  profile (speed, path linearity), group-size anomaly, posture cues, vehicle behavior, and
  multi-camera re-identification correlation. Full parameter definitions and defaults are
  in `PARAMETERS.md`.
- **FR-23A:** The system shall evaluate suspicious-activity parameters as **composite
  rules** (2+ parameters combined with a defined severity) rather than firing high/critical
  alerts from any single parameter alone. Posture cues specifically shall never trigger a
  high/critical alert without a corroborating proximity or temporal signal.
- **FR-23B:** The system shall support multi-camera re-identification correlation (same
  track re-appearing at non-adjacent cameras within a configurable window) to flag
  sector-scouting patterns, distinct from single-camera loitering.
- **FR-23C:** All suspicious-activity parameters and composite rules shall be editable
  per zone through the same operator UI and hot-reload path used for geofences (FR-16,
  FR-19), with changes versioned and attributable (§9 of `PARAMETERS.md`).
- **FR-23D:** New composite rules shall be run in shadow mode (logged, not alerted) against
  pilot data before being enabled for live alerting, per the field-tuning process in
  `PARAMETERS.md` §10.
- **FR-24:** The system shall detect movement during night-time/low-light conditions, using
  either enhanced visible-spectrum processing or IR/thermal input where available.
- **FR-25:** The dashboard shall visibly indicate when a detection was made under
  degraded (night/low-light) conditions, so operators can weight confidence accordingly.

### 4.7 Alerting & Dashboard
- **FR-26:** The system shall raise a real-time alert on the dashboard for every
  triggering event, with attached snapshot/clip evidence.
- **FR-27:** The system shall deduplicate alerts for the same physical event observed
  across multiple cameras or frames.
- **FR-28:** The system shall support alert acknowledgment and disposition (confirmed /
  false positive / needs follow-up) by an operator, logged with timestamp and user.
- **FR-29:** The system should support outbound notification to external channels (SMS,
  radio dispatch, C2 system webhook/API) for alerts above a defined severity.
- **FR-30:** The system shall log every detection, match, and alert with model version and
  confidence score for audit purposes.

### 4.8 Administration
- **FR-31:** The system shall support role-based access control (e.g. sentry, supervisor,
  admin, enrollment authority) with distinct permissions.
- **FR-32:** The system shall provide an audit log of configuration changes (geofences,
  enrollment, user roles) queryable by time range and actor.
- **FR-33:** The system shall support onboarding a new camera (registration + calibration)
  without requiring a full system redeploy.

---

## 5. Non-Functional Requirements

| Category | Requirement |
|---|---|
| **Latency** | Detection-to-alert latency at the edge should stay within a low single-digit-second budget for high-severity events; exact target to be confirmed against pilot hardware in Phase 3. |
| **Offline resilience** | All detection, tracking, and geofence-check logic shall function fully at the edge with no central connectivity; events buffer locally and sync when a link is available. |
| **Scalability** | The architecture shall support scaling from a single-BOP pilot to many BOPs without a redesign — horizontal scaling of edge nodes and central services. |
| **Security** | Service-to-service traffic shall use mTLS; all access shall be RBAC-gated; biometric data shall be encrypted at rest; the system shall support a fully air-gapped/on-prem deployment mode. |
| **Reliability** | The system shall degrade gracefully — a failure in one AI service (e.g. face match) shall not take down detection/tracking on the affected or any other camera. |
| **Explainability** | Every alert shall be traceable to the rule/model and confidence score that produced it. |
| **Portability** | The system shall run on commodity NVIDIA edge hardware (e.g. Jetson Orin class) and standard x86 servers centrally, without vendor lock-in on camera hardware. |
| **Data retention** | Snapshots, clips, and non-matched biometric data shall auto-expire per a configurable retention policy, enforced in code. |

---

## 6. Assumptions & Constraints

- Existing CCTV cameras support RTSP/ONVIF (or can be bridged to it); cameras with fully
  closed proprietary protocols are out of scope unless a bridge is available.
- Network connectivity between BOPs and any central server may be intermittent or absent
  for extended periods — this is a normal operating condition, not an edge case.
- Compute at the edge is realistically bounded (Jetson-class hardware, not a data-center
  GPU) — model choices must respect this from the start, not as a later optimization pass.
- Any future integration with a national biometric database is a legal/compliance
  decision outside engineering's control and is not assumed available during build.
- Lighting, weather (fog, dust), and camera age/quality at real border sites will be worse
  than lab test conditions — accuracy targets should be validated against field data, not
  just clean benchmark datasets.

---

## 7. Success Metrics

| Metric | Target (to be refined with end users in Phase 1) |
|---|---|
| Detection precision/recall (human & vehicle) | Established baseline in Phase 3, tracked per release |
| Face-match false-positive rate at operating threshold | Established in Phase 4, must be acceptable to end users before wider rollout |
| ANPR read accuracy on registered vs. unregistered plates | Established in Phase 4 |
| Geofence-edit-to-effect latency | Under target defined in FR-19 |
| Alert-to-dashboard latency | Under target defined in NFR latency budget |
| Camera uptime / auto-recovery success rate | Tracked from Phase 2 pilot onward |
| Suspicious-activity composite-rule false-positive rate per zone | Established during shadow-mode field tuning (`PARAMETERS.md` §10), before live alerting is enabled |
| Operator-reported alert usefulness (confirmed vs. false-positive ratio) | Tracked from Phase 6 pilot onward |
| Pilot site unattended soak duration without critical failure | Target set in Phase 7 exit criteria |

---

## 8. Risks & Mitigations

| Risk | Mitigation |
|---|---|
| Poor lighting/weather degrades detection accuracy at real BOPs | Dedicated night/low-light path (FR-24/25); field-collected retraining data in Phase 7 |
| Intermittent connectivity breaks alerting | Edge-first design, local buffering, store-and-forward sync |
| False positives erode operator trust and get ignored | Explainable rule-based behavioral logic first; visible confidence scores; disposition tracking (FR-28) to measure and tune over time |
| Face-match misuse or scope creep into general surveillance | Hard boundary in `RULES.md`: candidate-not-verdict, geofence-scoped detection only, RBAC on enrollment |
| Vendor/hardware lock-in limits future scaling | RTSP/ONVIF-standard ingestion, model-swappable architecture (see `ARCHITECTURE.md` §5) |
| Model drift/performance regression after an update | Model registry + benchmark-before-promote process (`ml/evaluation/`) |
| Camera physically moved, bumped, or tampered with, silently misaligning its geofence | Periodic calibration drift check flags affected fences as "unverified" until recalibrated (FR-21A) |
| Posture/kinematic parameters cause high false-positive rate if used as standalone triggers | Composite-rule requirement (FR-23A): no single behavioral parameter fires high/critical alone; shadow-mode validation before any new rule goes live |

---

## 9. Release Definition

- **MVP (end of Phase 4):** reliable ingestion, human/vehicle detection + tracking, face
  match against an enrolled DB, ANPR against a registered list — all logged, none yet
  gated behind dynamic geofencing or full alerting UX.
- **Field-ready v1 (end of Phase 6):** MVP + dynamic geofencing, behavioral/night-time
  detection, full alerting and dashboard, C2 integration.
- **Deployable v1 (end of Phase 7):** field-ready v1, hardened, load-tested, and validated
  at a real pilot BOP site.

Full phase-by-phase breakdown and exit criteria: see `PHASES.md`.
