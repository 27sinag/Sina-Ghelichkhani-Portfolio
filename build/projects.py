# -*- coding: utf-8 -*-
"""
Single source of truth for the portfolio.

Media ordering rules (from the source filenames in ImagesFinal/):
  * the number in a filename is the slot order in the gallery
  * "<n>.5" shares ONE slot with its neighbour, rendered as a split pair
  * a file named "... Thumbnail ..." is the CARD image only, not a gallery slot
  * if a slot holds both an image and a video, the image leads
Every entry below lists source files in final display order. `thumb` overrides
which media the card shows.
"""

CATEGORIES = [
    ("all",         "All Projects"),
    ("robotics",    "Robotics & Controls"),
    ("frc",         "FRC"),
    ("vehicles",    "Vehicles"),
    ("fabrication", "Fabrication & CAD"),
    ("computing",   "Electronics & Computing"),
]

# slot helpers: a string = one slot; a list/tuple of 2 = a split slot
P = [
dict(
    slug="electric-scooter",
    cad="Scooter", cad_sweep=180,
    title="Electric Scooter",
    tagline="Full-suspension scooter, designed and welded from scratch",
    cat="vehicles",
    subtitle="Solo · 2023–2024",
    tags=["TIG welding", "Waterjet aluminium", "Hub motor", "Suspension design"],
    specs=[("Top speed", "30 km/h"), ("Range", "50 km"), ("System", "36 V · 20 Ah · 350 W hub")],
    body="A full-suspension electric scooter I designed, welded, assembled and wired from scratch on a $500 budget. "
         "The chassis is waterjet-cut 6061 aluminium, TIG welded into a box, with front suspension that steers with the "
         "column. It tops out at 30 km/h, covers 50 km per charge and has run for two years without a repair.",
    thumb=["Scooter Thumbnail.jpg", "Scooter Thumbnail .5 .JPG"],
    media=["Scooter 1.mp4", "Scooter 2.jpg", "Scooter 4.jpg"],
),
dict(
    slug="wind-estimating-drone",
    title="3D Printed Wind-Estimating Drone",
    subtitle="Solo · UC Santa Cruz · 2025",
    tagline="A low-cost printed quadcopter that measures the wind from its own flight logs",
    cat="robotics",
    tags=["3D printed frame", "ArduPilot / QGroundControl", "Flight-log analysis", "Research"],
    specs=[("Frame", "6 printed parts · 5 iterations"), ("Electronics", "$600 budget"), ("Validated against", "Anemometer + ERA5")],
    body="A 3D printed quadcopter built during my first summer at UC Santa Cruz to test whether a cheap, printable UAV "
         "can estimate wind speed and direction from its own IMU logs using the Dynamic Particle Model. Hover estimates "
         "were compared against a ground anemometer and ERA5 reanalysis data at heights from 6 ft to 35 m.",
    media=["Drone 1.png", "Drone 2.png", "Drone Calculations.png", "DroneFlyingVideo.mp4"],
),
dict(
    slug="robot-arm",
    cad="Robot Arm", cad_sweep=360, cad_key="outer",
    hero=True,                     # the model that turns at the top of the page
    title="5-DOF Robot Arm",
    tagline="3D printed arm trained in Nvidia Isaac Lab",
    cat="robotics",
    status="In progress",
    tags=["5 DOF", "Reinforcement learning", "Isaac Lab", "3D printing"],
    specs=[("Degrees of freedom", "5"), ("Training", "Nvidia Isaac Lab"), ("Build", "3D printed + COTS")],
    subtitle="Solo · 2025–2026",
    body="A 5-DOF robot arm I designed and 3D printed around belt-driven joints, tapered roller bearings and a P5 "
         "crossed-roller bearing donated by Precision Motion Industries. It runs on stepper drivers and an Arduino with "
         "inverse kinematics for the first three axes, and is being trained in Nvidia's Isaac Lab.",
    media=["Robot Arm 1.jpg", "Robot Arm 1.MOV", "Robot Arm 2.jpg", "Robot Arm 3.png", "Robot arm 4.MOV",
           "Robot Arm 6.jpg", "Robot Arm 7.jpg", "Robot Arm 8.MOV", "Robot Arm 9.jpg", "Robot Arm 10.jpg"],
),
dict(
    slug="turreted-shooter",
    cad="FRC Spindexer 2026 bot", cad_sweep=360,
    title="Turreted Shooter",
    subtitle="FRC 4253 Raid Zero · 2026",
    tagline="360° turret shooter fed by a spindexer — 6 balls a second from anywhere on the field",
    cat="frc",
    tags=["Turret", "Flywheel shooter", "Spindexer", "CAD + CAM + CNC"],
    specs=[("Fire rate", "Up to 6 balls/s"), ("Turret", "280:11 · 360°"), ("Shooter", "6000 rpm direct drive")],
    body="I led the design and build of the spindexer and indexer, the shooter and turret, and the robot base for FRC 4253. "
         "A 250 rpm spindexer funnels balls into a vertical indexer that feeds a direct-driven flywheel shooter on a "
         "280:11 turret with an adjustable hood, so the robot can shoot from anywhere on the field.",
    media=["Spindex 1.jpg", "Spindex 1.5.JPG", "Spindex 2.MOV", "Spindex3.jpg", "Spindex3.MOV", "Spindex 4.JPG",
           "Spindex 5.jpg", "Spidex 6.jpg", "Spindex 7.jpg", "Spindex 8.jpg"],
),
dict(
    slug="high-throughput-shooter",
    title="High Throughput Shooter",
    subtitle="FRC 4253",
    tagline="Hopper-fed shooter built for cycle speed over aim",
    cat="frc",
    tags=["Flywheel shooter", "Hopper", "Machined spiral feed", "Polycarbonate"],
    specs=[("Team", "FRC 4253"), ("Storage", "Bulk polycarbonate hopper"), ("Feed", "Machined spiral plate")],
    body="A shooter built around a large polycarbonate hopper for FRC 4253. Game pieces are agitated in bulk and funnelled "
         "by a machined spiral plate into the flywheel, trading the turret's aiming freedom for raw throughput — the "
         "design bet was that cycle time would win more matches than precision.",
    review=True,
    media=["Dumper 1.jpg", "Dumper 2.jpg", "Dumper 3.jpg", "Dumper 3.5.jpg"],
),
dict(
    slug="cascading-elevator",
    cad="FRC Elevator 2025 Bot", cad_sweep=180,
    title="Cascading Elevator",
    subtitle="FRC 8503 Raid One · 2025",
    tagline="Pivoting two-stage elevator — 5 ft of reach in under half a second",
    cat="frc",
    tags=["Cascade rigging", "Constant-force spring", "Pivot", "Mechanism design"],
    specs=[("Reach", "5 ft in < 0.5 s"), ("Pivot", "90° on custom gears"), ("Matches", "37 played")],
    body="I designed and built the main elevator for FRC 8503: a two-stage cascading elevator, belt-driven on the first "
         "stage and rigged with strings on the second, counterbalanced by constant-force springs, and pivoting 90° on "
         "two large custom spur gears.",
    media=["FRC 1.png", "FRC 2.png", "FRC 3.png", "FRC 4.MOV", "FRC 5.png", "FRC 6.png", "FRC 7.png", "FRC 8.png"],
),
dict(
    slug="drone-thrust-stand",
    title="Drone Thrust Stand",
    subtitle="ATMOS Lab, UC Santa Cruz",
    tagline="Instrumented propulsion test rig running inside a fan array",
    cat="robotics",
    tags=["Load cells", "Data acquisition", "Wind tunnel", "Research"],
    specs=[("Lab", "ATMOS Lab, UCSC"), ("Measures", "Thrust · torque · current"), ("Environment", "Fan-array airflow")],
    body="A propulsion test stand built for the ATMOS Lab at UC Santa Cruz. A drone motor and propeller are mounted on an "
         "instrumented stand in front of a fan array so thrust, torque and electrical draw can be logged across wind "
         "speeds and incidence angles. This was my second-summer research at the ATMOS Lab, following on from the "
         "wind-estimating drone.",
    review=True,
    media=["ATMOS 1.png", "ATMOS 2.MOV", "ATMOS 3.jpg", "ATMOS 4.jpg"],
),
dict(
    slug="dune-buggy",
    title="Dune Buggy",
    subtitle="Co-project · 2026–present",
    tagline="Steel-frame electric buggy on four 5 kW hub motors",
    cat="vehicles",
    status="In progress",
    tags=["Welded steel frame", "Hub motors", "Hydraulic shocks", "Wiring"],
    specs=[("Drive", "4 × 5 kW hub motors"), ("Suspension", "1 m hydraulic shocks"), ("Control", "Raspberry Pi")],
    body="A full redesign of an older aluminium buggy, co-designed with another student and rebuilt in welded steel with "
         "a waterjet-cut belly pan. Four 5 kW hub motors each have their own battery; I planned the wiring and electrical "
         "system, which a Raspberry Pi will control. Still in progress — Ackermann steering is next.",
    media=["Dune Buggy 1.jpg"],
),
dict(
    slug="inverted-pendulum",
    title="Inverted Pendulum",
    tagline="Belt-driven pendulum with an absolute encoder and PID-tuned stepper",
    cat="robotics",
    status="In progress",
    tags=["Control systems", "PID", "Absolute encoder", "ESP32"],
    specs=[("Sensing", "Absolute through-bore encoder"), ("Actuation", "Belt-driven stepper"), ("Controller", "ESP32 + PID")],
    body="A belt-driven inverted pendulum. An absolute encoder on the pivot reads the rod angle into an ESP32, and a "
         "PID-tuned stepper drives the belt. Stacked washers on the rod raise its moment of inertia so it falls more "
         "slowly and gives the loop more time to react.",
    notes=[("How it works", "The added mass at the tip raises the rod's moment of inertia and moves its centre of "
                            "gravity away from the pivot, so it tips over more slowly and the controller has more time "
                            "to react."),
           ("What went wrong", "The setup can swing the pendulum round in full circles, but holding it upright needs "
                               "more torque and speed than the stepper can deliver to correct small errors in time."),
           ("Next", "Rebuild it larger with a faster, stronger motor so the loop can react in time.")],
    media=["IP 2.MOV", "IP 3.MOV", "IP 4.MOV", "IP 5.MOV", "IP 6.jpg"],
    thumb=["IP Thumbnail.png"],
),
dict(
    slug="crazy-kart",
    title="Crazy Kart",
    subtitle="Group project · 2025–2026",
    tagline="Hub-motor kart with a drift bar that lifts the rear onto caster wheels",
    cat="vehicles",
    tags=["Hub motor", "Drift bar", "Steering column", "Wiring"],
    body="A go-kart I designed and built with a group, driven by a 350 W hub motor with a steering column. A drift bar "
         "lifts the rear axle onto free-spinning shopping-cart wheels so the kart slides like it is drifting. I wired "
         "the entire kart, using similar components to my scooter.",
    notes=[("My part", "Co-designed and built the kart; wired all of the electronics — battery, motor controller and hub motor."),
           ("How it drifts", "Pulling the drift bar lifts the rear axle onto free-spinning caster wheels, so the back "
                             "steps out into oversteer.")],
    media=["Crazy Kart 1.jpg", "Crazy Kart 1.MOV", "Crazy Kart 3.JPG", "Crazy Kart 4.jpg"],
    thumb=["Crazy Kart 4.jpg"],
    thumb_note="slot 1 is a close-up selfie; the full-kart shot reads better on the card",
),
dict(
    slug="tank-drive-go-kart",
    title="Tank Drive Go-Kart",
    tagline="Skid-steer kart driven by independent left and right sides",
    cat="vehicles",
    tags=["Tank drive", "Skid steer", "Fabrication"],
    subtitle="Group project · 2023",
    body="A go-kart I co-designed and assembled with a team: four CIM motors through custom 5:1 waterjet-cut gearboxes, a "
         "box-channel frame held together with gussets, and a wooden seat. It steers by tank drive, driving the left and "
         "right sides at different speeds, with omni wheels to cut friction in turns.",
    notes=[("What went wrong", "Tank drive was poor at manoeuvring, and the wooden seat fell apart after heavy use."),
           ("What I took from it", "Both lessons fed into the Crazy Kart: a real steering column and a proper seat.")],
    media=["Tank Drive Kart 1.PNG"],
),
dict(
    slug="keyboard",
    title="Custom Alice Keyboard",
    subtitle="Solo · 2022–2023",
    tagline="Hand-wired ergonomic keyboard — the project that started all of this",
    cat="computing",
    tags=["Hand wiring", "Key matrix", "QMK firmware", "Laser-cut acrylic"],
    specs=[("Keys", "65"), ("Matrix", "5 × 13, COL2ROW"), ("Controller", "Arduino Pro Micro · QMK")],
    body="My first start-to-finish project: an Alice-layout mechanical keyboard built from stacked laser-cut acrylic, "
         "hand-wired as a diode matrix instead of using a bought PCB, and flashed with QMK firmware on an Arduino Pro Micro.",
    media=[["Keyboard 0.5.png", "Keyboard 1.0.png"]],
),
dict(
    slug="ball-balancing-robot",
    title="Ball Balancing Robot",
    tagline="3D printed parallel platform tracking a ball with OpenCV",
    cat="robotics",
    status="In progress",
    tags=["OpenCV", "Computer vision", "Parallel manipulator", "Raspberry Pi"],
    specs=[("Sensing", "Pi camera + colour tracking"), ("Actuation", "3-servo parallel platform"), ("Stack", "Raspberry Pi 4 · Python · OpenCV")],
    body="A fully 3D printed parallel manipulator driven by three servos. A Raspberry Pi 4 and Pi camera look up through a "
         "polycarbonate plate and use OpenCV colour detection to find and outline an orange ping-pong ball, tracking it "
         "even as it moves closer to or further from the camera.",
    notes=[("How it works", "Colour detection isolates the orange ball in each camera frame and draws an outline "
                            "around it; its position is what the platform tilts to correct."),
           ("What went wrong", "The servos I had could not react quickly enough to the ball's movement, so the platform "
                               "could not compensate in time."),
           ("Next", "A larger build with faster, stronger actuators — the same fix as the inverted pendulum.")],
    media=["Ball Balancing Robot 1.PNG", "Ball Balancing 2.MOV", "Ball Balancing Robot 3.png", "Ball Balancing.mp4"],
),
dict(
    slug="isaac-lab",
    title="Nvidia Isaac Sim / Isaac Lab",
    tagline="Simulation-trained robot policies",
    cat="robotics",
    tags=["Isaac Sim", "Isaac Lab", "Reinforcement learning", "Sim-to-real"],
    body="Work in Nvidia's Isaac Sim and Isaac Lab, building simulated environments and training robot policies in them "
         "before moving those policies onto real hardware.",
    review=True,
    media=["Nvidia 1.PNG", "Nvidia 2.mp4"],
),
dict(
    slug="cnc-projects",
    title="CNC Projects",
    tagline="CAD to CAM to chips, for competition and personal parts",
    cat="fabrication",
    tags=["Fusion 360 CAM", "Toolpathing", "Workholding", "Aluminium"],
    body="I am fluent in CAD and in CAM — programming the machine itself — and have used CNC mills and routers to make a "
         "wide range of parts for FRC and for personal projects, from fixture plates to finished mechanism components.",
    media=[["CNC 0.5.png", "CNC 1.0.PNG"], "CNC 2.png", "CNC 3.png", "CNC 4.png",
           "CNC 5.png", "CNC 6.png", "CNC 7.png"],
),
dict(
    slug="ionic-thruster",
    title="Ionic Thruster",
    tagline="Solid-state thrust from ionised air, no moving parts",
    cat="fabrication",
    tags=["High voltage", "Electrostatics", "3D printing"],
    specs=[("Potential", "≈400 kV"), ("Moving parts", "None")],
    body="An ionic thruster: a high-voltage converter (sold as 3.3 V to 400 kV) drives a sharp copper emitter and a "
         "flat aluminium collector. Ions stream from the emitter and drag the surrounding air with them, producing thrust "
         "with no moving parts.",
    notes=[("How it works", "The sharp copper emitter concentrates the field enough to ionise air; the ions accelerate "
                            "towards the dull aluminium collector and drag neutral air along, which is the thrust."),
           ("Note", "It runs on ordinary air rather than the argon or xenon used by real ion thrusters.")],
    media=["Ionic Thruster 1.png", "Ionic Thruster 2.png", "Ionic Thruster 3.png", "Ionic Thruster 4.jpg"],
),
dict(
    slug="polar-planimeter",
    title="Polar Planimeter",
    tagline="Green's Theorem, built in hardware",
    cat="fabrication",
    tags=["Green's Theorem", "Mechanism design", "Metrology"],
    specs=[("Principle", "Green's Theorem"), ("Error", "< 8.5%")],
    body="Green's Theorem in physical form, 3D printed: tracing the boundary of a shape integrates its area "
         "mechanically. Benchmarked on shapes of known area, it measured to within 8.5% error.",
    notes=[("How it works", "A roller inside turns a fine dial and a revolution counter through a worm and spur gear as "
                            "the outline is traced; the total roll is proportional to the enclosed area."),
           ("Design choice", "Both arms are the same length, which simplifies the Green's Theorem maths and the post-processing."),
           ("Result", "Traced polygons of known area — with a circle as the benchmark — to within 8.5% error.")],
    media=["Polar Planimeter 1.png"],
),
dict(
    slug="3d-printed-pc",
    title="3D Printed PC Setup",
    tagline="Desktop built into a custom printed enclosure",
    cat="computing",
    tags=["PC building", "Custom enclosure", "3D printing", "Cable management"],
    body="A desktop PC built into a custom enclosure with 3D printed panels, brackets and mounts — laid out around the "
         "hardware rather than the other way round, with the cable routing planned as part of the design.",
    review=True,
    media=["PC 1.jpg", "PC 2.jpg"],
),
dict(
    slug="3d-printed-mouse",
    title="3D Printed Mouse",
    tagline="A lightweight shell with material only where it earns its place",
    cat="computing",
    tags=["Weight optimisation", "Ergonomics", "3D printing"],
    body="A mouse designed to be as light as possible while staying comfortable to hold, with structure left in only where "
         "it was actually needed and removed everywhere else.",
    media=["Mouse 1.png", "Mouse 2.png"],
),
dict(
    slug="external-monitor",
    title="External Monitor",
    tagline="A salvaged laptop panel given a second life",
    cat="computing",
    tags=["Driver board", "Salvage", "Enclosure design"],
    body="An old laptop display panel repurposed into a working secondary monitor using an adapter driver board and a "
         "structural housing to support it.",
    media=["Monitor 1.png", "Monitor 2.png"],
    thumb=["Monitor 2.png"],
    thumb_note="slot 1 is an unlit black panel, so the driver-board side is used on the card",
),
dict(
    slug="cooling-fan",
    title="Laptop Cooling Fan",
    tagline="PWM-controlled fan bank aimed straight at the intakes",
    cat="computing",
    tags=["PWM control", "Thermal design", "3D printing"],
    body="A PWM-controlled set of fans, speed-adjustable by potentiometer, sitting in a 3D printed chassis that aims them "
         "directly at a laptop's intake vents for fresh air and better sustained cooling.",
    media=["Fan 1.PNG", "Fan 2.mp4"],
),
dict(
    slug="h-shifter",
    title="H-Shifter for Driving Simulator",
    tagline="Mechanically detented shifter with real gate feel",
    cat="fabrication",
    tags=["Mechanism design", "Detents", "Switch actuation", "3D printing"],
    body="An 8-position H-pattern shifter (including reverse) for my driving simulator, improved from an open-source "
         "design. Springs, a bearing and detents give the gate a real shifting feel, and eight limit switches wired to an "
         "Arduino Uno register each gear as a keyboard input.",
    notes=[("How it works", "A bearing rides over printed detents — hills and valleys — to give each gear a notchy, "
                            "mechanical feel; springs centre the lever in neutral."),
           ("Electronics", "Eight limit switches, one per gear position, are read by an Arduino Uno and sent to the "
                           "simulator as key presses.")],
    media=[["Shifter 0.5.png", "Shifter 1.0.png"], "Shifter 2.png", "Shifter 3.png", "Shifter 4.png"],
),
dict(
    slug="models",
    title="3D Printed Models",
    tagline="Aerospace hardware and mechanisms, printed to understand them",
    cat="fabrication",
    tags=["3D printing", "Aerospace", "Mechanisms"],
    body="Models I have 3D printed of aerospace engineering marvels and other real-world innovations worth taking apart "
         "and understanding.",
    media=["Models 1.png"],
),
]

# Deliberately not published yet
EXCLUDED = ["VR 2.jpg", "VR 3.jpg"]
