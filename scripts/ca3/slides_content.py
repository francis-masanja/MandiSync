"""Slide content shared by the PPTX and PDF builders.

The deck follows the CA3 PPT template: white background, Times New Roman,
LPU logo top-right on every slide, and the template's outline headings.
Each presenter gets a coloured divider slide and a soft bottom-right gradient
on the slides in their section.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import content as C  # noqa: E402

M = C.META

PRESENTERS = {
    "Francis Masanja": {
        "role": "INTRODUCTION & ARCHITECTURE",
        "key": "blue",
        "hex": "#1D4ED8",
        "rgb": (29, 78, 216),
    },
    "Minza Aron": {
        "role": "USER INTERFACE",
        "key": "purple",
        "hex": "#7C3AED",
        "rgb": (124, 58, 237),
    },
    "Amro": {
        "role": "SECURITY & IMPLEMENTATION",
        "key": "green",
        "hex": "#15803D",
        "rgb": (21, 128, 61),
    },
    "Vikie": {
        "role": "DATABASE & TESTING",
        "key": "brown",
        "hex": "#8B5E3C",
        "rgb": (139, 94, 60),
    },
    "Omer": {
        "role": "RESULTS & CONCLUSION",
        "key": "red",
        "hex": "#B91C1C",
        "rgb": (185, 28, 28),
    },
}


def divider(name: str) -> dict:
    p = PRESENTERS[name]
    return {
        "kind": "divider",
        "presenter": name,
        "role": p["role"],
        "color": p["key"],
    }


SLIDES = [
    {
        "kind": "title",
        "title": M["title"],
        "presented": [f"{m['name']} - {m['reg']}" for m in M["members"]],
        "supervisor": M["supervisor"],
        "session": M["semester"],
    },
    {
        "kind": "outline",
        "items": [
            "Problem Statement",
            "Existing System",
            "Proposed System",
            "Project Objectives",
            "Scope of the Project",
            "Technology Stack Used",
            "System Architecture",
            "Methodology / Workflow",
            "Modules Description",
            "UI Design and Screenshots",
            "Security and Validation",
            "Implementation Details",
            "Database Design",
            "Testing and Validation",
            "Results and Outputs",
            "Limitations and Future Work",
            "Team and Conclusion",
        ],
    },
    divider("Francis Masanja"),
    {
        "kind": "bullets",
        "title": "PROBLEM STATEMENT",
        "presenter": "Francis Masanja",
        "bullets": [
            "Farmers travel to a mandi without knowing the queue length or the remaining daily quota.",
            "Gate staff check arrivals by hand, and paper slips are copied into registers.",
            "Weighbridge readings are retyped, so one booking appears in several places.",
            "Farmers, gate operators and managers each rely on a separate view of the same visit.",
            "The result is long queues, wasted trips, typing errors and weak settlement records.",
        ],
    },
    {
        "kind": "two_col",
        "title": "EXISTING SYSTEM vs PROPOSED SYSTEM",
        "presenter": "Francis Masanja",
        "left_title": "Existing system",
        "left": [
            "Physical queues and phone calls",
            "Paper gate slips and manual registers",
            "Weights copied from the scale display",
            "No shared live queue",
            "Payout calculated later by hand",
        ],
        "right_title": "MandiSync",
        "right": [
            "One-hour slot booked in advance",
            "Signed QR pass or RFID at the gate",
            "Gross and tare posted by the scale node",
            "One live ledger for every role",
            "Net weight and payout calculated by the server",
        ],
    },
    {
        "kind": "bullets",
        "title": "PROJECT OBJECTIVES",
        "presenter": "Francis Masanja",
        "bullets": [
            "Give farmers a portal to find nearby mandis, compare quota and reserve a one-hour slot.",
            "Verify gate entry with a UHF RFID tag or an HMAC-signed QR pass.",
            "Read gross and tare from an HX711 scale and compute net weight and payout.",
            "Display one live queue for waiting, gate-verified, weighing and completed vehicles.",
            "Harden the prototype with JWT sessions, RBAC, Zod validation, rate limits and Turso.",
        ],
    },
    {
        "kind": "two_col",
        "title": "SCOPE OF THE PROJECT",
        "presenter": "Francis Masanja",
        "left_title": "Included in this build",
        "left": [
            "Farmer signup, login and five-step booking wizard",
            "Server-fed My bookings list and signed QR pass",
            "RFID and QR gate desk with camera scanner",
            "Weighbridge API and live queue ledger",
            "Admin overview, settings, light/dark theme and logs",
            "Prisma schema, Turso path and ESP32 firmware tree",
        ],
        "right_title": "Not included yet",
        "right": [
            "Real payment settlement or e-NAM integration",
            "SMS/OTP onboarding and device provisioning",
            "Server-enforced HMAC for ESP32 requests",
            "Offline IndexedDB pass cache and live receipt",
            "Automated unit, integration and E2E tests",
        ],
    },
    {
        "kind": "table",
        "title": "TECHNOLOGY STACK USED",
        "presenter": "Francis Masanja",
        "headers": ["Layer", "Technology", "Why"],
        "rows": [
            ("Application", "Next.js 16 App Router", "UI and API in one TypeScript project"),
            ("UI", "React 19, TypeScript 5.9", "Typed components and server/client boundaries"),
            ("Styling", "Tailwind CSS 4", "Pure Clay design tokens and responsive layout"),
            ("Auth", "NextAuth 4, bcryptjs", "JWT sessions and hashed passwords"),
            ("Validation", "Zod 4", "Signup, telemetry and query schemas"),
            ("Data", "Prisma 7 + libSQL", "SQLite locally, Turso when hosted"),
            ("Gate pass", "node:crypto, jsQR", "HMAC-signed QR and camera decoding"),
            ("Hardware", "ESP32, HX711, LittleFS", "Gate reader and load-cell scale nodes"),
        ],
        "widths": [1.7, 2.9, 5.4],
    },
    {
        "kind": "full_image",
        "title": "SYSTEM ARCHITECTURE",
        "presenter": "Francis Masanja",
        "image": "assets/diagrams/architecture.png",
        "caption": "Browsers use Next.js; devices call the telemetry API; Prisma is the single data access layer.",
    },
    {
        "kind": "full_image",
        "title": "METHODOLOGY / WORKFLOW",
        "presenter": "Francis Masanja",
        "image": "assets/diagrams/workflow.png",
        "caption": "Booking → gate → weighing → completion, with a LittleFS buffer for offline devices.",
    },
    divider("Minza Aron"),
    {
        "kind": "table",
        "title": "MODULES DESCRIPTION",
        "presenter": "Minza Aron",
        "headers": ["Module", "Responsibility"],
        "rows": [
            ("Farmer Portal", "GPS, mandi quota, crop, slot, signed QR pass and certificate."),
            ("Gate Desk", "RFID, QR token or camera scan; barrier decision and arrival time."),
            ("Weighbridge Ingest", "GROSS and TARE; net weight and payout calculation."),
            ("Queue Ledger", "Waiting, verified, weighing and completed loads in one table."),
            ("Auth & Admin", "JWT sessions, RBAC, network overview, settings and logs."),
            ("Hardware Ingest", "ESP32 gate/scale packets, including LittleFS batch sync."),
        ],
        "widths": [2.6, 7.4],
    },
    {
        "kind": "image_right",
        "title": "UI DESIGN AND SCREENSHOTS — FARMER",
        "presenter": "Minza Aron",
        "bullets": [
            "Five-step wizard: GPS, mandi quota, slot, pass and certificate.",
            "My bookings lists every pass with status, weight and payout.",
            "The server signs the QR token; the farmer just shows it at the gate.",
        ],
        "image": "assets/slides/farmer-pass.png",
        "caption": "Farmer portal: signed QR gate pass.",
    },
    {
        "kind": "image_right",
        "title": "UI DESIGN AND SCREENSHOTS — GATE AND QUEUE",
        "presenter": "Minza Aron",
        "bullets": [
            "Gate desk: RFID panel, signed-QR field, camera scanner and issued passes.",
            "A valid pass raises the barrier and sets the booking to GATE_VERIFIED.",
            "Queue ledger: gross, tare, net and payout on one row.",
        ],
        "image": "assets/slides/gate-open.png",
        "caption": "Gate desk after a signed QR pass is verified.",
    },
    divider("Amro"),
    {
        "kind": "bullets",
        "title": "SECURITY AND VALIDATION",
        "presenter": "Amro",
        "bullets": [
            "Signed gate pass: HMAC-SHA256 over booking, farmer, slot and issue time.",
            "Sessions: NextAuth JWT, bcrypt hashes and a role map in the proxy.",
            "Input validation: Zod schemas plus explicit coordinate and field checks.",
            "Rate limits: 5/min for signup and login, 100/min per IP and 50/min per device.",
            "Still open: device-request HMAC and a physical camera test.",
        ],
    },
    {
        "kind": "image_right",
        "title": "IMPLEMENTATION DETAILS — SIGNED QR PASS",
        "presenter": "Amro",
        "bullets": [
            "Token: MANDISYNC1.<base64 payload>.<base64 HMAC>.",
            "Claims bind booking id, farmer id, slot id and issue time.",
            "The server recomputes the HMAC and uses timingSafeEqual.",
            "The booking, farmer and slot must still match before the barrier opens.",
        ],
        "image": "assets/screenshots/09-farmer-4-pass.png",
        "caption": "The QR is a signed capability, not a guessable booking id.",
        "crop": "top",
    },
    divider("Vikie"),
    {
        "kind": "table",
        "title": "DATABASE DESIGN",
        "presenter": "Vikie",
        "headers": ["Table", "Key fields", "Relationship"],
        "rows": [
            ("User", "id, name, email (unique), passwordHash, role", "1 → many bookings/tasks"),
            ("Mandi", "id, name, location, lat/lon, daily quota", "1 → many slots/bookings"),
            ("Slot", "id, mandiId, start/end, isBooked", "1 → 0..1 booking"),
            ("Booking", "farmerId, mandiId, slotId (unique), crop, weights, status", "1 → many telemetry"),
            ("Telemetry", "bookingId, rfidTag, type, weightKg, deviceId", "belongs to booking"),
            ("Task", "assigneeId, bookingId?, description, dueAt", "user and booking links"),
        ],
        "widths": [1.6, 5.8, 2.8],
    },
    {
        "kind": "stats",
        "title": "TESTING AND VALIDATION",
        "presenter": "Vikie",
        "bullets": [
            "20 manual cases against the running build and a real SQLite file.",
            "Login and role isolation checked for farmer, operator and admin.",
            "Gate accept, reject, RFID and tampered QR tested.",
            "Booking validation, queue, admin, mobile, dark theme and logs checked.",
        ],
        "stats": [("19", "passed"), ("1", "known failure")],
        "note": "T18 fails by design: the repository has no automated test runner yet.",
    },
    divider("Omer"),
    {
        "kind": "stats",
        "title": "RESULTS AND OUTPUTS",
        "presenter": "Omer",
        "bullets": [
            "One booking completed from slot to payout.",
            "Signed QR verified, barrier raised, status GATE_VERIFIED.",
            "Scale node posted 6,450 kg gross and 3,950 kg tare.",
            "Server computed 2,500 kg net and ₹56,875 payout.",
        ],
        "stats": [("6,450", "gross kg"), ("3,950", "tare kg"), ("2,500", "net kg"), ("₹56,875", "payout")],
        "image": "assets/slides/queue.png",
    },
    {
        "kind": "two_col",
        "title": "LIMITATIONS AND FUTURE WORK",
        "presenter": "Omer",
        "left_title": "Open now",
        "left": [
            "ESP32 device HMAC is specified but not enforced.",
            "Telemetry routes do not write the Telemetry table yet.",
            "Screen 5 shows sample weights, not the live receipt.",
            "Camera scanner not tested on a physical phone.",
            "No automated unit or end-to-end suite.",
        ],
        "right_title": "Next steps",
        "right": [
            "Device signatures, heartbeat and provisioning.",
            "Vitest + Playwright and a CI pipeline.",
            "Live receipt route and telemetry logging.",
            "Database-only users and password reset.",
            "Offline IndexedDB pass cache and distributed rate limits.",
        ],
    },
    {
        "kind": "team",
        "title": "TEAM AND CONCLUSION",
        "presenter": "Omer",
        "rows": [
            ("Francis Masanja", "12529273", "Hardware, signed gate pass, QR scanner, deployment, report"),
            ("Minza Aron", "12529800", "Landing page, farmer wizard, Pure Clay UI, themes"),
            ("Amro", "12530529", "NextAuth, RBAC, proxy, CSP, rate limiting, validation"),
            ("Omer", "12530473", "Booking, gate, weighbridge and batch-sync APIs"),
            ("Vikie", "12524596", "Prisma schema, migrations, seeds, docs, test checklist"),
        ],
        "conclusion": "One record follows each load from the farmer's slot to the gate, the weighbridge and the payout.",
    },
    {
        "kind": "closing",
        "title": "THANK YOU",
        "subtitle": "Questions welcome.",
        "urls": [M["live_url"], M["repo"]],
    },
]
