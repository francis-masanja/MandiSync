"""Content for the MandiSync CA3 report.

The prose, tables and screen inventory live here so the HTML/PDF builder stays
readable. All statements reflect the code that is currently in the repository
(November 2026), including the gaps that are still open.
"""

META = {
    "title": "MandiSync: An IoT-Enabled Mandi Queue and Weighbridge Management System",
    "short_title": "MandiSync",
    "course": "CAP-227",
    "assessment": "Continuous Assessment No. 3",
    "university": "Lovely Professional University, Punjab",
    "semester": "Aug – Dec 2026",
    "supervisor": "Dr. Gaurav Kumar",
    "roll": "50",
    "date": "27 November 2026",
    "repo": "https://github.com/francis-masanja/MandiSync",
    "live_url": "https://mandi-sync-ten.vercel.app",
    "members": [
        {
            "name": "Francis Masanja",
            "reg": "12529273",
            "role": "Hardware integration & release",
            "short": "Francis",
        },
        {
            "name": "Minza Aron",
            "reg": "12529800",
            "role": "Frontend & design system",
            "short": "Minza",
        },
        {
            "name": "Amro",
            "reg": "12530529",
            "role": "Middleware & security",
            "short": "Amro",
        },
        {
            "name": "Omer",
            "reg": "12530473",
            "role": "Backend & API",
            "short": "Omer",
        },
        {
            "name": "Vikie",
            "reg": "12524596",
            "role": "Database & documentation",
            "short": "Vikie",
        },
    ],
}

ABSTRACT = (
    "MandiSync is a web and IoT system for agricultural mandis: the regulated markets where farmers "
    "bring produce to be weighed and sold. The prototype gives three roles one shared record. Farmers "
    "check nearby mandis, see the remaining daily quota and reserve a one-hour arrival slot; the gate "
    "desk verifies a UHF RFID tag or a signed QR pass and raises the barrier; the weighbridge records gross and "
    "tare weights and calculates the net weight and payout. A live ledger reads the same booking table, "
    "so every desk sees the same queue instead of a separate spreadsheet. The web application is built "
    "with Next.js 16, React 19 and TypeScript, uses Prisma 7 over SQLite/libSQL (Turso when hosted), and "
    "is protected by NextAuth sessions, role-based access control, Zod validation and rate limiting. Two "
    "ESP32 sketches live outside the website: a gate node with a UHF reader and relay, and a scale node "
    "with an HX711 load-cell amplifier. Devices speak JSON to the telemetry API and buffer packets in "
    "LittleFS when the network is down. This report documents the design, implementation, database, "
    "security posture, manual test results and live screenshots of the CA3 build. The deployed "
    "application is available at https://mandi-sync-ten.vercel.app and the source is published at "
    "https://github.com/francis-masanja/MandiSync."
)

SECTIONS = {
    "introduction": [
        "MandiSync is a web-based platform for agricultural mandis. It combines slot booking, gate entry, "
        "weighbridge recording and queue tracking in one place. A farmer can spot nearby mandis, see how "
        "much capacity is left and reserve an arrival window instead of driving out and joining an unknown "
        "line. On the staff side, the gate desk scans an RFID tag or a signed QR pass, the weighbridge screen logs "
        "gross and tare weights, and the queue ledger shows how many vehicles are waiting and how many have "
        "finished.",
        "The repository contains a Next.js 16 application, a Prisma 7 data model, a \u2018Pure Clay\u2019 design "
        "system, and a separate hardware tree with ESP32 firmware for the gate and scale nodes. The web app "
        "is the primary interface; the device code never runs inside the browser and talks only to the "
        "server API. The build is a functional prototype. The end-to-end path from booking to completion "
        "works against a real SQLite/Turso database, while device authentication, automated tests and "
        "receipt printing remain on the roadmap and are reported honestly in the limitations.",
    ],
    "problem": [
        "Most mandis still handle arrivals with physical queues, paper slips and phone calls. A farmer may "
        "travel a long distance without knowing whether the mandi has space or how long the line will be. "
        "Gate staff check entries by hand, and weighbridge readings are copied into registers, so the same "
        "booking ends up in several places. The result is long queues, unnecessary trips, typing errors and "
        "weak records at settlement. Nobody has a shared live view: farmers, gate operators and managers "
        "each rely on separate information.",
        "MandiSync addresses this by making one booking record the source of truth for the whole visit. The "
        "booking carries the farmer, mandi, slot, crop, estimated weight, vehicle and RFID tag. Gate "
        "verification changes the status of that record; the weighbridge writes both measurements back to it; "
        "the queue ledger and the admin overview read the same table. Duplicate entry disappears, the status "
        "is visible at every step, and device readings arrive through a controlled API instead of being "
        "retyped.",
    ],
    "objectives": [
        "Provide a farmer portal where a user can find nearby mandis, compare remaining daily quota and book a one-hour arrival slot.",
        "Verify gate entry with a UHF RFID tag or an HMAC-signed QR pass and update the booking status in the same transaction.",
        "Read gross and tare weights from an HX711 load cell through an ESP32 node, compute net weight and record the payout.",
        "Display a live queue ledger that tracks waiting, gate-verified, weighing and completed vehicles for every mandi.",
        "Harden the prototype for deployment with JWT sessions, role-based access control, schema validation, rate limiting, a durable libSQL database and a documented device protocol.",
    ],
    "scope": [
        "The delivered prototype includes the public landing page, farmer signup and login, a five-step farmer "
        "booking wizard (GPS, mandi and quota, slot, signed QR pass, sample weight certificate), a server-fed "
        "My bookings list, an RFID and signed-QR gate desk with a camera scanner, a queue ledger, an "
        "administrator overview, settings with light/dark themes and an exportable runtime log, a REST API "
        "under /api/v1, a six-table Prisma schema, migrations, seed scripts and an ESP32 "
        "hardware tree with protocol and wiring notes. The Turso/libSQL path and the Vercel deployment "
        "configuration are also in place.",
        "The prototype does not include real payment settlement, government or e-NAM integration, SMS/OTP "
        "onboarding, production device provisioning, server-enforced HMAC on ESP32 device calls, offline "
        "IndexedDB pass caching, a dedicated receipt route, or an automated unit/integration/end-to-end test "
        "suite. Gate-pass HMAC is implemented and verified server-side. Those "
        "items are listed as future work rather than presented as finished features.",
    ],
    "tech_justification": [
        "Next.js was chosen because the UI and the API can live in one TypeScript project. The App Router "
        "gives server components for the first data load and route handlers for the REST endpoints, so a "
        "separate backend service was not needed for a project of this size. React and Tailwind made the "
        "multi-role screens fast to build, and TypeScript caught shape mistakes before runtime. Next.js 16 "
        "also provides the proxy/middleware hook used for role checks and security headers.",
        "Prisma keeps the schema readable and the migrations reviewable. SQLite is frictionless for local "
        "development, and the libSQL adapter gives the same schema a hosted path through Turso without a "
        "rewrite. NextAuth, bcryptjs and Zod cover sessions, password hashing and input validation without "
        "extra infrastructure. In-memory rate limiting is deliberately simple; it is adequate for a single "
        "instance and is flagged for Redis/Vercel KV in production.",
        "The ESP32 platform was picked for the device tier because it is inexpensive, has built-in Wi-Fi and "
        "supports the UHF reader, relay and HX711 amplifier used by the gate and scale nodes. ArduinoJson "
        "keeps the payloads small, and LittleFS provides a flash-backed buffer when the mandi network drops. "
        "The web app never embeds firmware: the same API contract can be served by a real device, the Python "
        "simulator, or a manual operator action.",
    ],
    "architecture": [
        "The system has four tiers. Users reach React pages served by the Next.js App Router over HTTPS. The "
        "proxy (src/proxy.ts) checks the NextAuth JWT before a protected page or API route runs, applies the "
        "role map (farmer, operator, admin), and adds security headers such as CSP, X-Frame-Options and "
        "Referrer-Policy. Server components read through the shared data layer; client components call the "
        "/api/v1 route handlers.",
        "The data layer is a single module (src/server/db.ts) with two implementations behind one interface. "
        "When DATABASE_URL is set it uses Prisma 7 with the libSQL adapter, which works against a local "
        "SQLite file or a hosted Turso database. When DATABASE_URL is empty it uses an in-memory seed for "
        "classroom demos. Authentication reads demo users from data/users.json first and mirrors new accounts "
        "into the Prisma User table when a database is configured.",
        "When a farmer books a slot, the server signs a gate-pass token with HMAC-SHA256. The claims bind the "
        "booking id, farmer id, slot id and issue time, and the token is the payload of the QR code. The gate "
        "desk can verify the tag, paste the token, or scan the QR with the camera; the server recomputes the "
        "signature with a timing-safe comparison and checks that the booking, farmer and slot still match "
        "before it raises the barrier.",
        "The hardware tier sits outside the web app. The gate node reads a UHF tag over UART and posts it to "
        "/api/v1/telemetry/gate-verify; the response decides whether the relay raises the barrier. The scale "
        "node reads an HX711 amplifier and posts GROSS and TARE measurements to /api/v1/telemetry/weighbridge. "
        "Both nodes buffer JSON lines in LittleFS when Wi-Fi is unavailable and flush them through "
        "/api/v1/telemetry/batch-sync. The protocol document defines HMAC headers and a 300-second clock-skew "
        "window; server-side verification is the next hardware milestone.",
    ],
    "workflow": [
        "A farmer signs in and lands on /farmer. The wizard captures the farm location (device GPS or a "
        "preset), shows mandis sorted with Haversine distance, remaining daily quota, queue length and average "
        "turnaround, then asks for crop, estimated weight, vehicle number, RFID tag and a one-hour slot. On "
        "submit, POST /api/v1/bookings/create validates the session, role, required fields and coordinate "
        "ranges, creates or reuses the slot row, signs the gate-pass token, inserts the booking with status "
        "CONFIRMED and increments the mandi allocation and queue count. The farmer then sees the booking in "
        "My bookings, opens its signed QR pass and can print a sample weight certificate.",
        "At the mandi, the operator opens /gate and scans the tag, pastes the pass token, or scans the QR with "
        "the camera. POST /api/v1/telemetry/gate-verify either looks up a CONFIRMED booking by RFID or verifies "
        "the HMAC token and its booking/farmer/slot binding, then sets the booking to GATE_VERIFIED, records "
        "the arrival time and returns gate_open plus a barrier pulse. An unknown tag or a tampered token is "
        "denied and the UI plays an error tone. At the weighbridge the scale "
        "node posts GROSS, which sets WEIGHED_GROSS, then TARE, which computes net = gross \u2212 tare, writes "
        "the payout as net quintals \u00d7 rate, sets COMPLETED and shows the row in the queue ledger. The "
        "admin overview aggregates the same bookings into capacity, delivery and utilisation figures.",
    ],
    "ui_overview": [
        "The interface uses the \u2018Pure Clay\u2019 visual language: warm sand surfaces, translucent raised cards, "
        "soft inset shadows, rounded corners and a sage-green primary colour. Emerald marks primary actions "
        "and successful checks, amber signals waiting or capacity warnings, red marks errors, and warm greys "
        "carry body text. The farmer flow is a five-step wizard so a new user never has to understand the "
        "whole system at once, and a server-fed My bookings list keeps every pass one click away. Gate and "
        "weighbridge controls are deliberately large because they are used at a busy counter; the gate desk "
        "shows the RFID panel, the signed-QR field, the camera scanner and the issued-pass list side by side.",
        "The shell adapts to the role. A desktop sidebar and a mobile bottom bar show only the panels the "
        "signed-in role can open; the top bar carries the theme toggle, role chip and user menu. Settings "
        "holds the profile, the light/dark choice and the runtime log viewer. Every page shares the same "
        "header, card, button and badge treatment, so moving between farmer, gate and admin screens feels "
        "consistent even though the content differs.",
    ],
    "usability": [
        "The same header, card style and button treatment appear on every screen. The main action sits at the "
        "bottom of each wizard step, while destructive or irreversible actions stay off the primary path. "
        "Validation messages are written in plain language, and the wizard keeps the farmer\u2019s earlier choices "
        "visible when moving back and forward.",
        "High-contrast text, short headings and a small palette keep the interface readable outdoors. Touch "
        "targets are large enough for a phone or a counter tablet, and tables gain horizontal scroll rather "
        "than squeezing columns. Status is never conveyed by colour alone: every badge also carries a word "
        "such as CONFIRMED, GATE_VERIFIED, WEIGHED_GROSS or COMPLETED.",
        "The layout is responsive at 390 px, 768 px and 1440 px. Focus styles are visible, forms use real "
        "labels and buttons, and the theme is applied before first paint to avoid a flash. The biggest "
        "remaining accessibility gap is that no formal audit or screen-reader pass has been recorded.",
    ],
    "db_overview": [
        "The project uses a relational model. SQLite is the local database and Turso (libSQL) is the hosted "
        "option; the same Prisma schema and migrations work for both. Prisma is the only access layer: the "
        "schema defines the tables, the migrations create them, and the generated client provides typed "
        "queries. If DATABASE_URL is empty the runtime falls back to an in-memory seed, which is convenient "
        "for a demonstration but unsuitable for production because data disappears on restart.",
        "Six tables model the domain. User owns bookings and tasks. Mandi owns slots and bookings. A Slot is "
        "booked by at most one Booking. A Booking has many Telemetry rows, one per measurement. Task links an "
        "assignee and an optional booking to follow-up work. The queue, gate, weighbridge and admin views all "
        "read these records, so there is no second copy of the truth.",
    ],
    "data_management": [
        "Bookings are inserted by the booking service and updated by the gate and weighbridge services. Reads "
        "use typed Prisma queries; the queue view aggregates counts from the same booking table, and the admin "
        "page sums capacity and delivered weight. The schema enforces a unique email per user and a unique "
        "slot per booking, which prevents two bookings from claiming the same window. Slot rows are created "
        "with an upsert keyed by mandi, hour and day, so repeated bookings do not duplicate the window.",
        "Zod validates telemetry payloads, batch packets and mandi query parameters. The booking route adds "
        "explicit checks for required fields and latitude/longitude ranges. Passwords are hashed with bcrypt; "
        "secrets stay in environment variables and are never sent to the browser. Access control is applied "
        "twice: the proxy rejects an unauthenticated or wrong-role request, and sensitive handlers repeat the "
        "check with the permission matrix. The remaining data risks are the in-memory fallback, the JSON user "
        "store and the missing server-side device signature check.",
    ],
}

TIMELINE = [
    ("1", "Requirement Analysis", "18 Aug 2026", "24 Aug 2026", "24 Aug 2026", "Completed"),
    ("2", "Literature Review / Existing System Study", "25 Aug 2026", "05 Sep 2026", "05 Sep 2026", "Completed"),
    ("3", "System Design and Planning", "06 Sep 2026", "11 Sep 2026", "11 Sep 2026", "Completed"),
    ("4", "UI/UX Design and Wireframes", "08 Sep 2026", "14 Sep 2026", "14 Sep 2026", "Completed"),
    ("5", "Database Design", "13 Sep 2026", "17 Sep 2026", "20 Sep 2026", "Completed"),
    ("6", "Frontend Development", "18 Sep 2026", "23 Sep 2026", "18 Sep 2026", "Completed"),
    ("7", "Backend and API Development", "18 Sep 2026", "28 Sep 2026", "21 Sep 2026", "Completed"),
    ("8", "System Integration", "22 Sep 2026", "15 Oct 2026", "27 Nov 2026", "Completed"),
    ("9", "Testing and Debugging", "20 Oct 2026", "28 Oct 2026", "27 Nov 2026", "Partial"),
    ("10", "Documentation and Final Submission", "29 Oct 2026", "05 Nov 2026", "27 Nov 2026", "Completed"),
]

WEEK_SCHEDULE = [
    ("Week 1", "Requirement gathering and problem identification", "Requirements document", "Completed"),
    ("Week 2", "System analysis and technology selection", "System specification", "Completed"),
    ("Week 3", "Architecture and UI/UX design", "Architecture diagram and wireframes", "Completed"),
    ("Week 4", "Database modelling and implementation planning", "ER diagram and migration plan", "Completed"),
    ("Week 5", "Farmer portal and booking API", "Working booking flow", "Completed"),
    ("Week 6", "Gate desk, weighbridge API and queue ledger", "End-to-end arrival flow", "Completed"),
    ("Week 7", "Authentication, RBAC and validation", "Protected role workspaces", "Completed"),
    ("Week 8", "Design system, responsive shell and themes", "Pure Clay UI", "Completed"),
    ("Week 9", "Hardware sketches, protocol and simulator", "Gate/scale nodes and protocol", "Completed"),
    ("Week 10", "Turso migration, deployment and reporting", "Hosted configuration and CA3 report", "Completed"),
]

ROLE_TABLE = [
    ("Farmer", "Own deliveries", "/farmer, /settings", "Book a slot, view the QR pass, follow status, change theme, export logs"),
    ("Gate Operator", "Gate and queue", "/gate, /queue, /settings", "Verify RFID/QR, raise the barrier, record gross and tare weights, reconcile the ledger"),
    ("Administrator", "Whole network", "/admin, /gate, /queue, /settings", "See every mandi and booking, inspect telemetry and diagnostics, reset demo data, inherit operator desks"),
]

TECH_STACK = [
    ("Application", "Next.js 16.3.5 (App Router, Turbopack)", "Routing, server components, API route handlers, proxy"),
    ("UI", "React 19.3, TypeScript 5.9", "Component model and static typing"),
    ("Styling", "Tailwind CSS 4.1, tw-animate-css, Lucide React", "Pure Clay tokens, layout, icons and motion"),
    ("Auth", "NextAuth 4.24 (JWT strategy), bcryptjs 3", "Credentials sign-in, session cookie, password hashing"),
    ("Gate pass", "Node crypto HMAC-SHA256, jsQR 1.4", "Signed QR pass and in-browser camera decoding"),
    ("Validation", "Zod 4.6", "Request, telemetry and query schemas"),
    ("Data", "Prisma 7.10, @prisma/adapter-libsql, @libsql/client", "Typed queries, migrations, SQLite/Turso access"),
    ("Database", "SQLite (local) / Turso libSQL (hosted)", "Durable relational storage"),
    ("Hardware", "ESP32, ArduinoJson, HX711, LittleFS", "Gate reader/barrier node and load-cell scale node"),
    ("Tooling", "ESLint 9, tsc, tsx, Prisma CLI, Playwright (report capture)", "Lint, type-check, scripts, live screenshots"),
    ("Deployment", "Vercel + Turso", "Hosted application and database"),
]

MODULES = [
    ("Farmer Portal", "Guided booking wizard: GPS, mandi quota, crop, weight, slot, QR pass and certificate.", "Farmer details, mandi, slot, crop, weight, vehicle, RFID", "Booking record and QR pass"),
    ("Gate Control Desk", "Verifies an RFID tag or signed QR pass, updates the booking and animates the barrier decision.", "RFID tag or QR token, device ID", "Gate-open decision, barrier pulse, booking status"),
    ("Weighbridge Ingest", "Accepts GROSS and TARE measurements, computes net weight and payout.", "Weight, measurement type, moisture, device ID", "Net weight, payout fields, completed status"),
    ("Queue Ledger", "Lists waiting, gate-verified, weighing and completed vehicles with weights and payout.", "Optional mandi filter", "Booking list and aggregate metrics"),
    ("Auth & Admin", "Login, signup, JWT sessions, role checks, network overview and diagnostics.", "Email/password, session cookie", "Role-scoped workspace"),
    ("Hardware Ingestion", "Receives gate and scale telemetry, including offline LittleFS batches.", "JSON packets from ESP32 nodes", "Stored measurements and sync result"),
]

DB_TABLES = [
    {
        "name": "User",
        "table": "users",
        "description": "A person who can sign in. Role decides the workspace.",
        "fields": [
            ("id", "String (UUID)", "PK", "Primary identifier"),
            ("name", "String", "Not null", "Display name"),
            ("email", "String", "Unique, not null", "Login identifier"),
            ("passwordHash", "String", "Not null (password_hash)", "bcrypt hash, cost 10"),
            ("role", "String", "Default 'farmer'", "farmer | operator | admin"),
        ],
    },
    {
        "name": "Mandi",
        "table": "mandis",
        "description": "A procurement centre with coordinates and a daily quota.",
        "fields": [
            ("id", "String (UUID)", "PK", "Primary identifier"),
            ("name", "String", "Not null", "Mandi name"),
            ("location", "String", "Not null", "District and state"),
            ("latitude / longitude", "Float", "Not null", "Used for Haversine distance"),
            ("maxDailyKg", "Int", "Not null", "Daily procurement capacity"),
            ("allocatedTodayKg", "Int", "Not null", "Booked weight today"),
            ("activeQueueCount", "Int", "Not null", "Vehicles currently in queue"),
            ("avgWaitMinutes", "Int", "Not null", "Rolling average turnaround"),
        ],
    },
    {
        "name": "Slot",
        "table": "slots",
        "description": "A one-hour arrival window at a mandi.",
        "fields": [
            ("id", "String (UUID)", "PK", "Composed as mandiId:slot:day in DB mode"),
            ("mandiId", "String", "FK -> Mandi", "Owning mandi"),
            ("startTime / endTime", "DateTime", "Not null", "One-hour window"),
            ("isBooked", "Boolean", "Default false", "Set when a booking claims the slot"),
            ("booking", "Booking?", "One-to-one", "At most one booking per slot"),
        ],
    },
    {
        "name": "Booking",
        "table": "bookings",
        "description": "The central record followed from booking to payout.",
        "fields": [
            ("id", "String (UUID)", "PK", "Booking identifier"),
            ("farmerId", "String", "FK -> User", "Owner of the booking"),
            ("mandiId / slotId", "String", "FK -> Mandi / Slot", "Destination and window; slotId unique"),
            ("farmerName / phone / village", "String", "Not null", "Farmer contact block"),
            ("farmerLat / farmerLon", "Float", "Not null", "Origin used for distance"),
            ("cropType / cropVariety", "String", "Not null / optional", "Commodity"),
            ("estimatedKg", "Int", "Not null", "Farmer estimate"),
            ("vehicleNumber / rfidTag", "String", "Not null", "Gate identity"),
            ("status", "String", "Default PENDING", "CONFIRMED, GATE_VERIFIED, WEIGHED_GROSS, COMPLETED"),
            ("actualGrossKg / actualTareKg / actualNetKg", "Float?", "Nullable", "Weighbridge results"),
            ("ratePerQuintal / totalPayoutInr", "Int?", "Nullable", "Settlement fields"),
            ("gateEntryAt / grossWeighedAt / tareWeighedAt", "DateTime?", "Nullable", "Lifecycle timestamps"),
            ("hmacToken", "String?", "Nullable", "HMAC-SHA256 signed gate-pass token (QR payload)"),
        ],
    },
    {
        "name": "Telemetry",
        "table": "telemetry_logs",
        "description": "One measurement or device event for a booking.",
        "fields": [
            ("id", "String (UUID)", "PK", "Primary identifier"),
            ("bookingId", "String", "FK -> Booking", "Related load"),
            ("rfidTag", "String", "Not null", "Tag observed by the device"),
            ("type", "String", "Default GROSS", "GROSS, TARE or device event"),
            ("weightKg", "Float", "Not null", "Measured weight"),
            ("moisturePct", "Float?", "Nullable", "Optional quality reading"),
            ("deviceId", "String", "Not null", "Gate or scale node"),
            ("source", "String", "Default LIVE", "LIVE_SENSOR_ADC or LITTLEFS_BUFFER"),
            ("createdAt", "DateTime", "Default now()", "Ingest time"),
        ],
    },
    {
        "name": "Task",
        "table": "tasks",
        "description": "Follow-up work assigned to a user, optionally tied to a booking.",
        "fields": [
            ("id", "String (UUID)", "PK", "Primary identifier"),
            ("description", "String", "Not null", "Work to do"),
            ("assigneeId", "String", "FK -> User", "Responsible person"),
            ("bookingId", "String?", "FK -> Booking, nullable", "Optional related load"),
            ("dueAt", "DateTime?", "Nullable", "Deadline"),
            ("createdAt", "DateTime", "Default now()", "Creation time"),
        ],
    },
]

RELATIONSHIPS = [
    ("User", "Booking", "1 : many", "A farmer owns many bookings; each booking belongs to one user."),
    ("Mandi", "Slot", "1 : many", "A mandi publishes many one-hour slots."),
    ("Mandi", "Booking", "1 : many", "A mandi receives many bookings."),
    ("Slot", "Booking", "1 : 0..1", "A slot is claimed by at most one booking (slotId is unique)."),
    ("Booking", "Telemetry", "1 : many", "Each load can have gross, tare and device measurements."),
    ("User", "Task", "1 : many", "Tasks are assigned to a user."),
    ("Booking", "Task", "1 : 0..many", "A task may reference a booking."),
]

API_ENDPOINTS = [
    ("GET", "/api/health", "Public health probe; reports memory or database storage."),
    ("POST", "/api/auth/signup", "Create a farmer account (Zod + bcrypt + 5/min rate limit)."),
    ("POST", "/api/auth/callback/credentials", "NextAuth credential sign-in (5/min rate limit)."),
    ("GET", "/api/v1/mandis", "List mandis with optional distance, slots and pagination."),
    ("GET", "/api/v1/queue/status", "Bookings, logs, mandis and aggregate metrics."),
    ("POST", "/api/v1/bookings/create", "Farmer-only booking creation with field and coordinate checks."),
    ("POST", "/api/v1/telemetry/gate-verify", "Validate an RFID tag or signed QR token and return the barrier decision."),
    ("POST", "/api/v1/telemetry/weighbridge", "Record GROSS or TARE; computes net and payout."),
    ("POST", "/api/v1/telemetry/batch-sync", "Flush up to 1000 buffered LittleFS packets."),
    ("POST", "/api/v1/reset", "Admin-only demo reset (no-op in database mode)."),
]

SECURITY_TABLE = [
    ("Authentication", "NextAuth credentials provider, JWT session (30 days), bcrypt cost 10, generic error message"),
    ("Role checks", "Path-to-role map in src/proxy.ts plus a permission matrix repeated inside sensitive handlers"),
    ("API isolation", "Unauthenticated API calls receive 401, wrong roles receive 403; API routes never redirect to HTML"),
    ("Input validation", "Zod schemas for signup, telemetry, batch sync and mandi queries; manual checks for booking fields"),
    ("Rate limiting", "5/min signup and credential submission, 100/min per IP and 50/min per device on telemetry (in-memory)"),
    ("Headers", "CSP, X-Content-Type-Options, X-Frame-Options DENY, X-XSS-Protection, Referrer-Policy, Permissions-Policy"),
    ("Secrets", "NEXTAUTH_SECRET, DATABASE_URL and TURSO_AUTH_TOKEN live in environment variables; .env is git-ignored"),
    ("Gate pass", "HMAC-SHA256 token binds booking, farmer, slot and issue time; timing-safe signature check before the barrier opens"),
    ("Device identity", "HMAC-SHA256 headers defined in the device protocol; server-side verification is the next hardware step"),
]

TEST_CASES = [
    ("T01", "Public landing and login", "Open / and /login in a clean browser", "Landing renders; protected routes redirect to /login", "Pass"),
    ("T02", "Credential sign-in", "Sign in as farmer@example.com", "Session created and /farmer opens", "Pass"),
    ("T03", "Role landing", "Sign in as operator and admin", "Operator lands on /gate, admin on /admin", "Pass"),
    ("T04", "Role isolation", "Open /admin as a farmer", "Redirect to /unauthorized", "Pass"),
    ("T05", "Farmer booking", "Complete the five-step wizard and reserve 08:00–09:00", "Booking created with status CONFIRMED", "Pass"),
    ("T06", "Validation: missing fields", "POST booking with an empty farmerName", "400 with the missing field list", "Pass"),
    ("T07", "Validation: coordinates", "POST booking with farmerLat = 200", "400 invalid latitude", "Pass"),
    ("T08", "Gate accept (QR)", "Paste the signed pass token at /gate and verify", "Signature valid, gate_open true, GATE_VERIFIED, barrier raises", "Pass"),
    ("T09", "Gate reject (RFID)", "Scan UHF-TAG-UNAUTHORIZED", "gate_open false, access denied, error tone", "Pass"),
    ("T19", "Gate pass tamper", "Change one character in the QR token and verify", "Signature invalid, gate stays closed", "Pass"),
    ("T20", "Gate accept (RFID)", "Scan the booked UHF tag at /gate", "gate_open true, status GATE_VERIFIED", "Pass"),
    ("T10", "Weighbridge gross", "POST 6450 kg GROSS for the booking", "Status WEIGHED_GROSS, gross stored", "Pass"),
    ("T11", "Weighbridge tare", "POST 3950 kg TARE for the booking", "Net 2500 kg, payout ₹56,875, status COMPLETED", "Pass"),
    ("T12", "Queue ledger", "Open /queue after completion", "Row shows G/T/N weights, payout and COMPLETED", "Pass"),
    ("T13", "Admin overview", "Open /admin after completion", "Bookings, delivered weight and capacity update", "Pass"),
    ("T14", "Responsive layout", "Open landing at 390 px width", "Mobile header, stacked hero and queue card", "Pass"),
    ("T15", "Dark theme", "Choose Dark clay in /settings", "Theme persists after reload; applied before paint", "Pass"),
    ("T16", "Runtime logs", "Enable verbose mode, scan a tag, open /settings", "Debug/info entries listed; export and clear controls present", "Pass"),
    ("T17", "Health probe", "GET /api/health", "storage reports database or memory", "Pass"),
    ("T18", "Automated suite", "npm run test", "No test runner configured", "Fail (documented)"),
]

RESULTS = [
    ("Mandi network", "4", "Karnal, Khanna, Kota and Indore; 45.0 t combined daily capacity"),
    ("Booking created", "1", "Booking id generated, status CONFIRMED, signed QR token issued"),
    ("Gate decision", "GATE_VERIFIED", "Signed QR pass verified (HMAC-SHA256); barrier pulse 15 s"),
    ("Gross weight", "6,450 kg", "Recorded by SCALE-01"),
    ("Tare weight", "3,950 kg", "Recorded by SCALE-01"),
    ("Net weight", "2,500 kg (25.00 qtl)", "Computed by the server"),
    ("Payout", "₹56,875", "Net quintals × ₹2,275/qtl"),
    ("Final status", "COMPLETED", "Visible in the queue ledger and admin overview"),
]

LIMITATIONS = [
    ("In-memory fallback", "When DATABASE_URL is empty the runtime uses an in-memory seed, so data disappears on restart and is not shared reliably between route bundles."),
    ("JSON user store", "Authentication reads data/users.json first; the Prisma User table is a mirror, not the primary store."),
    ("Device HMAC not enforced", "The protocol defines X-Device-Id, X-Device-Timestamp and X-Device-Signature, but the server does not verify them yet."),
    ("Device session", "The proxy still requires a NextAuth session for /api/v1/telemetry, so a real ESP32 cannot call the deployed API until a device-auth exemption ships."),
    ("Telemetry persistence gap", "The weighbridge and gate routes update the booking but do not call db.logTelemetry, so the Telemetry table stays empty; the gate terminal also filters for RFID_UHF/SERVO_BARRIER types that the API does not emit."),
    ("Sample certificate", "The Screen 5 certificate uses fixed sample weights (6500 / 4000 / 2500 kg) and prints the current page; it does not yet render the live booking as a dedicated receipt."),
    ("Camera path untested on hardware", "The jsQR camera scanner is implemented, but the capture run used the paste-token path; no physical phone-camera test is recorded."),
    ("Offline pass copy", "The UI says the pass is cached offline, but the signed token is not yet stored in IndexedDB; losing the network means losing the QR view."),
    ("No automated tests", "There is no Vitest/Jest or Playwright test suite in the repository; this report's tests were executed manually."),
    ("Single-instance rate limiting", "Rate limits are held in a process-local Map, so they reset on deploy and are not shared across serverless instances."),
    ("Demo reset in DB mode", "POST /api/v1/reset returns success but is a no-op when Prisma is active."),
    ("No device heartbeat", "The heartbeat endpoint is specified but not implemented, so device last-seen cannot be shown."),
]

FUTURE = [
    ("Device auth", "Enforce HMAC signatures and a 300-second clock window on every telemetry call, exempt device routes from the HTML session redirect, and add a heartbeat endpoint."),
    ("Testing", "Add Vitest unit tests for the data and validation layers plus Playwright end-to-end tests for booking, gate and weighing; run lint, type-check, test and build in CI."),
    ("Receipt route", "Implement /pass/print as a server route that renders the real booking, weights and payout as a printable PDF."),
    ("Telemetry log", "Call db.logTelemetry from the gate and weighbridge routes, emit RFID_UHF and SERVO_BARRIER events, and surface them in the gate terminal and admin page."),
    ("Database-only auth", "Move users and sessions fully into Prisma, then add admin user management and a database-backed password reset."),
    ("Payments and integration", "Add settlement/DBT reconciliation, e-NAM or government API adapters, and SMS/OTP onboarding for farmers."),
    ("Offline pass", "Cache the signed pass in IndexedDB with an expiry and verify it at the gate when the network is down."),
    ("Observability", "Move rate limiting to Redis/Vercel KV, add structured server logs and metrics, and set up alerts for failed device syncs."),
]

REFERENCES = [
    "Next.js 16 documentation — App Router, route handlers, proxy and caching. https://nextjs.org/docs",
    "React 19 documentation — components, hooks and server/client boundaries. https://react.dev",
    "TypeScript 5.9 handbook — strict typing and module resolution. https://www.typescriptlang.org/docs/",
    "Tailwind CSS 4 documentation — utility-first styling and CSS variables. https://tailwindcss.com/docs",
    "Prisma 7 documentation — schema, migrations, client and libSQL adapter. https://www.prisma.io/docs",
    "Turso documentation — libSQL database, auth tokens and HTTP/WebSocket access. https://docs.turso.tech",
    "NextAuth.js v4 documentation — credentials provider, JWT sessions and callbacks. https://next-auth.js.org",
    "Zod documentation — schema validation and error flattening. https://zod.dev",
    "OWASP Application Security Verification Standard — authentication, access control and input validation. https://owasp.org/www-project-application-security-verification-standard/",
    "Espressif ESP32 Arduino core — Wi-Fi, HTTPClient, LittleFS and hardware serial. https://docs.espressif.com/projects/arduino-esp32/",
    "bogde/HX711 Arduino library — load-cell amplifier interface. https://github.com/bogde/HX711",
    "MandiSync live application — hosted on Vercel with a Turso database. https://mandi-sync-ten.vercel.app",
    "MandiSync repository — source, migrations, hardware protocol and project documentation. https://github.com/francis-masanja/MandiSync",
]

CONTRIBUTIONS = [
    ("Francis Masanja", "12529273", "Hardware integration & release", "ESP32 gate/scale sketches, device protocol, signed gate-pass HMAC, QR camera scanner, Turso/Vercel deployment, CA3 capture and report assembly", "hardware/, src/server/auth/pass.ts, src/features/gate/QrScanner.tsx, scripts/migrate-turso.ts, next.config.ts, docs/ca3/"),
    ("Minza Aron", "12529800", "Frontend & design system", "Landing page, farmer wizard, Pure Clay tokens, responsive shell, light/dark theme", "src/app/page.tsx, src/features/farmer/, src/features/system/ThemeProvider.tsx, src/app/globals.css"),
    ("Amro", "12530529", "Middleware & security", "NextAuth options, JWT callbacks, role map, CSP headers, rate limiting and validation review", "src/proxy.ts, src/server/auth/, src/server/rate-limit.ts, src/shared/validation/"),
    ("Omer", "12530473", "Backend & API", "Booking, gate, weighbridge and batch-sync routes; net-weight and payout logic; health probe", "src/app/api/v1/, src/server/db.ts"),
    ("Vikie", "12524596", "Database & documentation", "Prisma schema, migrations, seed data, ER model, reference docs and test checklist", "prisma/, scripts/seed-users.js, docs/reference/, hardware/test-checklist.md"),
]

SCREENS = [
    ("01-login.png", "Sign-in screen", "Public", "One credential form for all three roles; role decides the destination."),
    ("02-signup.png", "Farmer sign-up", "Public", "Self-service farmer account with validation and automatic sign-in."),
    ("03-landing-hero.png", "Landing page — hero", "Public", "Explains the three roles and previews the live queue board."),
    ("05-landing-mobile.png", "Landing page — mobile", "Public", "The same hierarchy at 390 px with a compact header and stacked cards."),
    ("06-farmer-1-gps.png", "Farmer — step 1, GPS and bookings", "Farmer", "The server-fed My bookings list sits above the GPS step and captures the farm origin."),
    ("07-farmer-2-mandi.png", "Farmer — step 2, mandi quota", "Farmer", "Compare mandis by distance, remaining quota, queue length and turnaround."),
    ("08-farmer-3-slot.png", "Farmer — step 3, slot and vehicle", "Farmer", "Pick a one-hour window, estimated weight, vehicle plate and RFID tag."),
    ("09-farmer-4-pass.png", "Farmer — step 4, signed QR pass", "Farmer", "The confirmed booking exposes its HMAC-signed QR token and pass details."),
    ("10-farmer-5-receipt.png", "Farmer — step 5, certificate", "Farmer", "Sample weighment certificate layout with gross, tare, net and payout."),
    ("14-gate-idle.png", "Gate desk — idle", "Operator", "RFID panel, signed-QR token field, camera scanner and issued-pass list."),
    ("15-gate-open.png", "Gate desk — QR accepted", "Operator", "A signed QR token verifies, the booking becomes GATE_VERIFIED and the barrier rises to 90°."),
    ("16-queue-after-gate.png", "Queue ledger — after gate", "Operator", "The same booking is now visible in the shared ledger after gate verification."),
    ("19-queue-completed.png", "Queue ledger — completed", "Operator", "Gross 6450 kg, tare 3950 kg, net 2500 kg and ₹56,875 payout on one row."),
    ("22-farmer-completed.png", "Farmer — completed booking", "Farmer", "My bookings shows the finished load with net weight and payout beside its signed pass."),
    ("17-admin-overview.png", "Admin overview", "Administrator", "Network capacity, booking counts and mandi allocation in one view."),
    ("21-admin-after.png", "Admin overview — after completion", "Administrator", "Delivered weight and completed count update from the same booking table."),
    ("11-settings-light.png", "Settings — light clay", "All roles", "Profile, access scope, theme choice and diagnostics entry point."),
    ("12-settings-dark.png", "Settings — dark clay", "All roles", "The persisted dark palette, applied before first paint."),
    ("20-settings-logs.png", "Settings — diagnostics", "All roles", "Verbose toggle, level filters, search, export and a 500-entry ring buffer."),
]
