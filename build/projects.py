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
    tags=["TIG welding", "Waterjet aluminium", "BLDC drive", "Suspension design"],
    specs=[("Top speed", "22 mph / 35 km/h"), ("Motor", "350 W · 24 V BLDC"), ("Battery", "20 Ah")],
    body="An electric scooter with a full suspension system that I designed, welded, assembled and wired from scratch. "
         "The chassis is built from waterjet-cut aluminium plate, TIG welded into a stressed frame. It runs a 350 W 24 V "
         "brushless motor on a 20 Ah pack, for a top speed of 35 km/h (22 mph).",
    thumb=["Scooter Thumbnail.jpg", "Scooter Thumbnail .5 .JPG"],
    media=["Scooter 1.mp4", "Scooter 2.jpg", "Scooter 4.jpg"],
),
dict(
    slug="autonomous-drone",
    title="Autonomous Drone",
    tagline="Manual and waypoint-autonomous flight with logged telemetry",
    cat="robotics",
    tags=["Flight controller", "Autonomy", "Telemetry logging", "Databases"],
    specs=[("Modes", "Manual + autonomous"), ("Telemetry", "Logged to database")],
    body="An autonomous drone that flies both manually and autonomously, using the same class of hardware as the drones "
         "used to spray pesticide over large fields. Flight data is logged and stored in a database so runs can be "
         "replayed and analysed afterwards.",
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
    body="A 5-DOF robot arm designed and fabricated with a 3D printer and off-the-shelf hardware. The arm is trained in "
         "Nvidia's Isaac Lab to reach target positions and carry out tasks, so policies can be learned in simulation "
         "before they ever touch the physical joints.",
    media=["Robot Arm 1.jpg", "Robot Arm 1.MOV", "Robot Arm 2.jpg", "Robot Arm 3.png", "Robot arm 4.MOV",
           "Robot Arm 6.jpg", "Robot Arm 7.jpg", "Robot Arm 8.MOV", "Robot Arm 9.jpg", "Robot Arm 10.jpg"],
),
dict(
    slug="turreted-shooter",
    cad="FRC Spindexer 2026 bot", cad_sweep=360,
    title="Turreted Shooter",
    subtitle="FRC 4253",
    tagline="Slewing turret fed by a spiral spindexer",
    cat="frc",
    tags=["Turret", "Flywheel shooter", "Indexer", "CAD + CAM"],
    specs=[("Team", "FRC 4253"), ("Rotation", "Slewing turret ring"), ("Feed", "Spiral spindexer")],
    body="A turret-mounted shooter for FRC 4253. A spiral spindexer collects game pieces and feeds them single-file into "
         "a flywheel and hood assembly carried on a slewing ring, so the robot can keep the shot aimed at the goal while "
         "the drivetrain moves independently underneath it.",
    review=True,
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
    subtitle="FRC 8503",
    tagline="Multi-stage lift with a long reach from a short retracted height",
    cat="frc",
    tags=["Cascade rigging", "Linear motion", "CAD", "Mechanism design"],
    specs=[("Team", "FRC 8503"), ("Type", "Cascading multi-stage"), ("Drive", "Single motor, rigged stages")],
    body="A cascading elevator for FRC 8503. The stages are rigged so they all extend together off one motor, which buys a "
         "long vertical reach from a compact retracted package while staying inside the robot's starting volume, carrying "
         "the intake and scoring end effector up to height.",
    review=True,
    media=["FRC 1.png", "FRC 2.png", "FRC 3.png", "FRC 4.MOV", "FRC 5.png", "FRC 6.png", "FRC 7.png", "FRC 8.png"],
),
dict(
    slug="drone-thrust-stand",
    title="Drone Thrust Stand & Wind Estimation",
    subtitle="ATMOS Lab, UC Santa Cruz",
    tagline="Instrumented propulsion test rig running inside a fan array",
    cat="robotics",
    tags=["Load cells", "Data acquisition", "Wind tunnel", "Research"],
    specs=[("Lab", "ATMOS Lab, UCSC"), ("Measures", "Thrust · torque · current"), ("Environment", "Fan-array airflow")],
    body="A propulsion test stand built for the ATMOS Lab at UC Santa Cruz. A drone motor and propeller are mounted on an "
         "instrumented stand in front of a fan array so thrust, torque and electrical draw can be logged across wind "
         "speeds and incidence angles. The resulting data supports wind-estimation work, where the aircraft infers the "
         "wind field it is flying through from its own propulsion response.",
    review=True,
    media=["ATMOS 1.png", "ATMOS 2.MOV", "ATMOS 3.jpg", "ATMOS 4.jpg"],
),
dict(
    slug="dune-buggy",
    title="Dune Buggy",
    tagline="Tube-frame buggy chassis",
    cat="vehicles",
    status="In progress",
    tags=["Tube frame", "Welding", "Chassis design"],
    body="A tube-frame dune buggy — a welded space frame with a mounted seat, built up from raw tube in the shop. Still in progress: the chassis is together and the drivetrain and bodywork are the next jobs.",
    review=True,
    media=["Dune Buggy 1.jpg"],
),
dict(
    slug="inverted-pendulum",
    title="Inverted Pendulum",
    tagline="Belt-driven cart-pole that swings up and balances",
    cat="robotics",
    tags=["Control systems", "Closed-loop feedback", "Linear rail", "Encoders"],
    specs=[("Type", "Linear cart-pole"), ("Actuation", "Belt-driven carriage"), ("Loop", "Angle + position feedback")],
    body="A linear inverted pendulum built on a belt-driven rail. The controller reads pendulum angle and carriage "
         "position and commands the drive motor to swing the pendulum up and then hold it balanced upright — a classic "
         "unstable-plant problem that only stays solved while the loop keeps running.",
    review=True,
    media=["IP 2.MOV", "IP 3.MOV", "IP 4.MOV", "IP 5.MOV", "IP 6.jpg"],
    thumb=["IP Thumbnail.png"],
),
dict(
    slug="crazy-kart",
    title="Crazy Kart",
    tagline="Welded kart chassis with a full driver station",
    cat="vehicles",
    tags=["Welded frame", "Steering linkage", "Driver ergonomics"],
    body="A driveable kart built on a welded frame with a racing seat, steering column and pedal box. Everything from the "
         "chassis geometry to the driver position was laid out, fabricated and assembled in the shop.",
    review=True,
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
    body="A go-kart steered by tank drive: the left and right sides are driven independently, so turning is a matter of "
         "differential speed rather than a steering rack. Built as a team project, from the seat panel out to the drive "
         "electronics.",
    review=True,
    media=["Tank Drive Kart 1.PNG"],
),
dict(
    slug="keyboard",
    title="Custom Mechanical Keyboard",
    tagline="The project that started all of this",
    cat="computing",
    tags=["PCB wiring", "Soldering", "Firmware", "3D printing"],
    body="My first start-to-finish project: I designed, fabricated, hand-wired and programmed a mechanical keyboard from "
         "scratch in middle school. It is the project that pulled me into engineering and programming in the first place.",
    media=[["Keyboard 0.5.png", "Keyboard 1.0.png"]],
),
dict(
    slug="ball-balancing-robot",
    title="Ball Balancing Robot",
    tagline="Stewart-style platform closing the loop with OpenCV",
    cat="robotics",
    tags=["OpenCV", "Computer vision", "3 servos", "Closed-loop control"],
    specs=[("Sensing", "Colour-blob tracking"), ("Actuation", "3 servo platform"), ("Stack", "Python + OpenCV")],
    body="A ball balancing platform that uses OpenCV to locate the ball — colour recognition gives the centroid each "
         "frame — and drives three servos to tilt the plate and keep the ball where it belongs.",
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
    body="A 3D printed ionic thruster. A lightweight printed frame holds the electrode pair, and a high-voltage converter "
         "(≈400 kV) ionises the surrounding air and accelerates the ions to produce thrust with no moving parts at all.",
    media=["Ionic Thruster 1.png", "Ionic Thruster 2.png", "Ionic Thruster 3.png", "Ionic Thruster 4.jpg"],
),
dict(
    slug="polar-planimeter",
    title="Polar Planimeter",
    tagline="Green's Theorem, built in hardware",
    cat="fabrication",
    tags=["Green's Theorem", "Mechanism design", "Metrology"],
    specs=[("Principle", "Green's Theorem"), ("Error", "< 8.5%")],
    body="An application of Green's Theorem in physical form: tracing the boundary of a shape integrates its area "
         "mechanically. The planimeter measures the area of a traced polygon to within 8.5% error.",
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
    body="A realistic H-pattern shifter for driving simulators. Mechanical resistance and detents give the gate a real "
         "shifting feel, while switches at each gear position report the selected gear to the simulator.",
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
