extends Node3D
## PP Traffic Junction — smooth car motion + orbit camera.
##
## Left-hand traffic (India): each approach keeps to the left-hand lane, so a left turn
## hugs the near corner and a right turn has to cross the opposing lane.
## Cars follow arc-length paths, keep a gap behind the car in front, and yield before
## entering the junction if a conflicting path is already occupied — so they no longer
## drive through each other.
##
## RMB+drag orbit | Scroll zoom | 1/2/3 strategy | N/P/U/C scenario | B behaviour | Space pause | R restart
## Everything is also clickable: the buttons along the bottom do the same thing, so
## nobody watching a demo has to be told which keys to press.

const TrafficSimScript = preload("res://scripts/traffic_sim.gd")
const STRATEGIES := ["fixed-time", "queue-responsive", "vehicle-actuated"]
const SCENARIOS := ["Normal", "Peak", "Uneven", "Chaos", "Your road"]
const BEHAVIOURS := ["Rule-following", "Free-left", "Real-world"]
const BEHAVIOUR_LABELS := ["Rule-following", "Free-left", "Realistic"]
const VEHICLE_KINDS := ["car", "truck", "bus"]
const KIND_LABELS := {"car": "Car", "truck": "Truck", "bus": "Bus"}
const FLEET_DEFAULT := {"car": 0.80, "truck": 0.12, "bus": 0.08}
const KIND_HALF_LEN := {"car": 1.45, "truck": 2.55, "bus": 3.15}
const KIND_HALF_WID := {"car": 0.75, "truck": 0.90, "bus": 0.98}
const KIND_SPEED := {"car": 1.00, "truck": 0.70, "bus": 0.58}
## Wheelbase used to aim the body on a curve. Cars stay on the path tangent;
## trucks and buses point from the rear axle toward the front, so they do not
## spin around their middle like a toy.
const KIND_WHEELBASE := {"car": 0.0, "truck": 3.35, "bus": 4.25}
## How far the turn apex is pulled into the junction (0 = car-tight corner).
const KIND_TURN_WIDEN := {"car": 0.0, "truck": 0.40, "bus": 0.55}
## Extra slowdown in the box on left/right. Straight still uses KIND_SPEED.
const KIND_TURN := {"car": 1.00, "truck": 0.52, "bus": 0.42}


func _behaviour_label(name: String) -> String:
	var i := BEHAVIOURS.find(name)
	if i >= 0:
		return String(BEHAVIOUR_LABELS[i])
	return name

# --- Geometry (units are metres-ish) ---------------------------------------
## Lane centre offset from the road centreline. Opposing lanes therefore sit 5.2
## apart, comfortably clear of the 3.4 at which two paths count as conflicting. At
## the 1.9 this started with there was only 0.4 of headroom, so cars passing each
## other normally were on the edge of giving way for no reason — and a left turn,
## which is an arc of about this radius, was far tighter than a 2.9-long car
## would really manage.
const LANE := 2.6
## Half width of one carriageway
const ROAD_HALF := 5.2
## Half width of the junction box
const JUNCTION_HALF := 5.2
## Distance from the junction centre to the stop line. Far enough back that a
## stopped car's nose stays out of the junction box.
const STOP_LINE := 7.0
## Gap between queued cars (front to front); the car body is 2.9 long
const CAR_SPACING := 3.4
## On green the front car may start from a couple of lengths back so the queue
## actually rolls with the light. On red, only a free-left / jump at the line.
const RELEASE_BACK_GREEN := 6.0
const RELEASE_BACK_RED := 1.5
## How far back a car appears. A long queue starts further back still, so the
## tail of the queue is never stacked on top of itself.
const SPAWN_BACK := 40.0
## How far past the junction a car drives before it is removed
const EXIT_DIST := 45.0
## Roads run well past the exit point so a long queue still has tarmac under it.
## Chaos traffic arrives faster than the junction can clear it, so the queues grow
## for as long as the demo runs — at the 240 this used to be, a queue of about 35
## cars reached the end of the tarmac and the next car appeared on the grass.
const ROAD_LENGTH := 400.0
const GROUND_SIZE := 520.0
## Furthest back a car is drawn. Past this the model still counts it — it is in the
## queue and in every number on screen — there is just no room left on the road to
## show it, so the HUD reports the overflow instead of quietly lying about it.
const MAX_VISIBLE_BACK := 170.0
const CAR_Y := 0.62

# --- Motion ----------------------------------------------------------------
## Real seconds per 1 simulated second (slower = more realistic pacing)
const SEC_PER_SIM_TICK := 0.45
## Speeds are in metres per real second, and one real second is 1/0.45 simulated
## seconds, so they have to be about 2.2x a believable road speed for the cars to
## keep up with the model. 17 works out at roughly 28 km/h through the junction.
## Getting this wrong is not just cosmetic: at the speeds this started with, the
## model was letting cars go faster than the pictures could clear the junction, and
## the whole thing gridlocked.
## Cars roll up the approach at APPROACH_SPEED and ease down to CREEP_SPEED as they
## close on the car in front, instead of every car moving at one flat speed.
const APPROACH_SPEED := 20.0
const CREEP_SPEED := 5.5
const STRAIGHT_SPEED := 17.0
## Turns are taken slowly and the car picks up speed again once it is out the far side
const TURN_SPEED := 9.0
const EXIT_SPEED := 20.0
## How hard a car eases off as the gap to the car in front closes
const BRAKE_GAIN := 2.2
## Minimum clear distance the car in front must have moved before the next one follows
const MIN_GAP := 3.4
## Car body, used for working out whether two of them are touching. Centre-to-centre
## distance is not enough on its own: two cars crossing at right angles can be over
## 3 apart and still have their corners inside each other, which is how the first
## version of this check let cars clip through one another at a measured 3.002.
const CAR_HALF_LEN := 1.45
const CAR_HALF_WID := 0.75
## Clear air kept around every body. Even with one car side-on to another, the two
## padded bodies only reach 2.8 across, and opposing lanes are 5.2 apart, so cars in
## neighbouring lanes still pass each other freely.
const BODY_MARGIN := 0.3
## Two inflated bodies further apart than this cannot be touching. Buses are long.
const NEIGHBOUR_RANGE := 12.0
## Halvings used when working out how far a car can move before it hits someone
const CLEAR_STEPS := 6
## Two paths conflict if they pass within this distance inside the junction. Set to
## the same value as MIN_GAP: opposing lanes are 5.2 apart, so parallel movements
## still count as safe, but anything tighter than a car length has to give way.
const CONFLICT_RADIUS := 3.4
## Samples along the turn inside the junction
const ARC_SAMPLES := 12
## Spacing used when resampling a path for conflict tests
const DENSIFY_SPACING := 0.6
## Arrow on the roof, in the car's own frame. 0 faces the front. Positive yaw
## turns toward +X, which is the driver's left when the car is facing +Z —
## the first version had those two the wrong way around.
const ARROW_YAW := {
	"left": 90.0,
	"straight": 0.0,
	"right": -90.0,
}

## Which side of the junction each movement leaves by — mirrors traffic_sim.gd
const TURN_DESTINATION := {
	"N": {"straight": "S", "left": "E", "right": "W"},
	"S": {"straight": "N", "left": "W", "right": "E"},
	"E": {"straight": "W", "left": "S", "right": "N"},
	"W": {"straight": "E", "left": "N", "right": "S"},
}

const APPROACHES := ["N", "E", "S", "W"]
const MOVEMENTS := ["left", "straight", "right"]

## Vehicles one approach can discharge per simulated second under fixed-time signals:
## 25 s of green in a 58 s cycle, at 1.2 s per vehicle. Mirrors APPROACH_CAPACITY in
## sim/scenarios.py, where the tests check it really does follow from the timings.
## Used to tell the viewer whether the traffic on screen is something the junction
## could ever cope with.
const APPROACH_CAPACITY := 0.36

var sim
var strategy_i := 0
var scenario_i := 1
## Cars a minute typed in for each road, used by the "Your road" traffic level.
## Starts at 12 a minute (0.20 a second), the same as Peak.
var custom_rates: Dictionary = {"N": 0.20, "E": 0.20, "S": 0.20, "W": 0.20}
var road_spins: Dictionary = {}
## The race: three copies of the model on the same traffic, stepped together.
const RACE_TICKS := 600
const RACE_TICKS_PER_SEC := 12.0
const RACE_BAR_WIDTH := 190.0
const RACE_QUEUE_FULL := 60.0
var race_sims: Array = []
var race_accum := 0.0
var race_bars: Array = []
var race_waits: Array = []
var race_names: Array = []
var lbl_race_clock: Label
var lbl_race_note: Label
var behaviour_i := 0
var fleet: Dictionary = FLEET_DEFAULT.duplicate()
var min_green_s := 12
var mix_value_labels: Dictionary = {}
var lbl_min_green: Label
## Set above zero to pin the traffic instead of picking a random seed, so the
## headless checks and screenshots can repeat the same run
var fixed_seed := 0
var paused := false
var accum := 0.0

var world: Node3D
var cars_root: Node3D
var light_meshes: Dictionary = {}

# --- HUD nodes -------------------------------------------------------------
## The readout is built from real controls rather than one big block of text. The
## first version printed twelve lines in the same grey font, so the two numbers the
## whole project is about were no easier to spot than the keyboard help.
var lbl_strategy: Label
var lbl_scenario: Label
var lbl_behaviour: Label
var lbl_load: Label
var big_wait: Label
var big_flow: Label
var lbl_right: Label
var lbl_red: Label
var lbl_giveway: Label
var lbl_clock: Label
var lbl_phase: Label
var lbl_turns: Label
var lbl_mean_q: Label
## strategy index -> metric key -> Label
var compare_cells: Dictionary = {}
var lbl_compare_note: Label
var compare_frozen := false
## How long the paired comparison runs, in simulated seconds. Long enough for
## several signal cycles, short enough that the button feels instant.
const COMPARE_TICKS := 180
const COMPARE_NAMES := ["Fixed-time", "Queue-resp.", "Vehicle-act."]
const STRATEGY_NAMES := ["Fixed-time", "Queue-responsive", "Vehicle-actuated"]

## The Your junction card asks about a junction in the words of someone who drives
## through one, then maps each answer onto a setting the model already has.
const START_TRAFFIC := [
	"Cars keep moving and the queues stay short",
	"Queues build up but clear on each green",
	"One road is much busier than the others",
	"The queue never clears, even after a green",
]
const START_DRIVERS := [
	"Drivers wait for green",
	"Some drivers turn left on red when it is clear",
	"Some also go right on red after a long wait",
]
## [button on the controls bar, answer in the Your junction card, mix]
const FLEET_PRESETS := [
	["Cars", "Almost all cars", {"car": 1.0, "truck": 0.0, "bus": 0.0}],
	["City", "Some trucks and buses", {"car": 0.80, "truck": 0.12, "bus": 0.08}],
	["Heavy", "Lots of trucks and buses", {"car": 0.50, "truck": 0.30, "bus": 0.20}],
]
## The verdict uses the same fair test as the Python experiments: every method on the
## same ten traffic patterns of ten simulated minutes. One 180 s seed, which is what
## Compare all shows, can be a lucky draw.
const VERDICT_SEEDS := 10
const VERDICT_TICKS := 600
## Queue in the last third of a run against the middle third. Over every set-up the
## Your junction card offers, a method that keeps up stayed at 1.07 or below and one that
## could not clear its traffic was at 1.35 or above.
const GROWING_QUEUE := 1.25

## The "Your junction" card: the three questions, then the answer to them
var junction_card: Control
var junction_questions: Control
var junction_answer: Control
var lbl_junction_now: Label
var start_traffic_buttons: Array = []
var start_driver_buttons: Array = []
var start_fleet_buttons: Array = []
var lbl_result_setup: Label
var lbl_result_verdict: Label
var lbl_result_saved: Label
## strategy index -> [name, wait, cars per hour, time lost] labels
var result_cells: Array = []
## strategy index -> the button that puts that method on the junction
var watch_buttons: Array = []
var save_button: Button
## [strategy index, seed] still to run, and what each finished run measured
var verdict_jobs: Array = []
var verdict_runs: Array = []
var verdict_total := 0
var verdict_best := -1
## Fixed when the verdict starts, so nothing changed mid-way mixes two set-ups
var verdict_setup: Dictionary = {}
## approach -> {bar, fill_style, count, dot}
var queue_rows: Dictionary = {}
var strategy_buttons: Array = []
var scenario_buttons: Array = []
var behaviour_buttons: Array = []
var pause_button: Button
var spark_host: Control
var spark_line: Line2D
var lbl_wait_note: Label
var hud_strip: Control
var hud_left: Control
var hud_right: Control
## name -> the card itself, so each readout can be shown or hidden on its own
var hud_panels: Dictionary = {}
var hud_toggles: Dictionary = {}
var tip_bubble: PanelContainer
var tip_label: Label
var tip_owner: Control
## Recent average-waiting-time samples, one per simulated second
var wait_history: Array = []

## Colours used to say "this is fine / this is getting bad / this is broken"
const COL_GOOD := Color(0.30, 0.85, 0.45)
const COL_WARN := Color(1.00, 0.72, 0.20)
const COL_BAD := Color(0.95, 0.30, 0.28)
const COL_ACCENT := Color(0.45, 0.78, 1.00)
const COL_DIM := Color(0.68, 0.72, 0.78)
## Queue length at which an approach stops counting as coping
const QUEUE_WARN := 6
const QUEUE_BAD := 14
## Average wait, in simulated seconds, at which the headline number stops being green.
## Roughly: up to a quarter of a signal cycle is normal, a whole cycle is bad.
const WAIT_WARN := 15.0
const WAIT_BAD := 40.0
## Samples kept in the live graph (one a simulated second)
const SPARK_SAMPLES := 90

## id -> {
##   node, approach, movement, key, state,
##   target, yaw,                            # state == "queue"
##   hold_t,                                 # state == "hold"
##   poly, cum, total, s, s_stop,             # state == "cross"
##   entered_box, cleared_box                 # claim on the junction
## }
## state: "queue" | "hold" | "cross"
var visuals: Dictionary = {}
## approach -> Array of ids waiting at the stop line for a safe gap
var holds: Dictionary = {}
## approach -> cars queued in the model but too far back to fit on the road
var undrawn: Dictionary = {}
## Running total of cars that had to wait at the stop line before it was safe to go
var gave_way_total := 0
## key -> Array[Vector3] canonical path (stop line -> exit)
var canonical_paths: Dictionary = {}
## "N:left:truck" etc. Wider arcs for long vehicles. Cars keep canonical_paths.
var turn_paths: Dictionary = {}
## key -> Array[Vector3] densified points inside the junction, for conflict tests
var conflict_samples: Dictionary = {}
## "keyA|keyB" -> bool
var conflict_cache: Dictionary = {}

var car_colour_i := 0
var car_cols: Array = [
	Color(0.2, 0.6, 1.0), Color(0.9, 0.2, 0.2), Color(1.0, 0.85, 0.1),
	Color(0.92, 0.92, 0.95), Color(0.3, 0.9, 0.4), Color(0.8, 0.3, 1.0), Color(1.0, 0.5, 0.1),
]

var cam: Camera3D
var yaw := 45.0
var pitch := 38.0
var distance := 34.0
var dragging := false


func _ready() -> void:
	for a in APPROACHES:
		holds[a] = []
		undrawn[a] = 0
	_build_paths()
	_build_environment()
	_build_hud()
	_reset_sim(false)
	print("Traffic demo ready — left-hand traffic, cars yield in the junction.")


func _reset_sim(warm: bool = true) -> void:
	for id in visuals.keys():
		var n: Node = visuals[id]["node"]
		n.queue_free()
	visuals.clear()
	for a in APPROACHES:
		holds[a] = []
		undrawn[a] = 0
	gave_way_total = 0
	wait_history.clear()
	var new_seed: int = fixed_seed if fixed_seed > 0 else randi_range(1, 9999)
	sim = TrafficSimScript.new(
		STRATEGIES[strategy_i], SCENARIOS[scenario_i], new_seed, BEHAVIOURS[behaviour_i]
	)
	sim.set_custom(fleet, min_green_s, custom_rates)
	if warm:
		for i in range(8):
			sim.step()
			_ingest_sim_events()
			_sample_metrics()
	_update_lanes(0.0, true)
	# Sync here as well as on click, so changing the setting from code — the
	# screenshot tool does — still leaves the buttons telling the truth
	_sync_buttons()
	_update_hud()


## One point for the live graph per simulated second. Kept separate from _process so
## anything that fast-forwards the model can keep the graph honest.
func _sample_metrics() -> void:
	wait_history.append(sim.live_wait_s())
	while wait_history.size() > SPARK_SAMPLES:
		wait_history.pop_front()


# ---------------------------------------------------------------------------
# Lane geometry (left-hand traffic)
# ---------------------------------------------------------------------------

## Every lane is derived from the direction of travel rather than typed out per arm,
## because deciding "which side is the driver's left" by hand is how the two sides of
## the road got swapped the first time this was written.
## Positions along an approach are measured as "back" — metres behind the stop line.

## Direction pointing out of the junction along each arm. Godot's forward is -z,
## so the "north" arm lies at negative z.
const ARM_OUTWARD := {
	"N": Vector3(0, 0, -1),
	"S": Vector3(0, 0, 1),
	"E": Vector3(1, 0, 0),
	"W": Vector3(-1, 0, 0),
}


func _approach_direction(approach: String) -> Vector3:
	return -(ARM_OUTWARD[approach] as Vector3)


## The driver's left: right = d x up = (-d.z, d.x), so left is the negative of that.
func _left_of(d: Vector3) -> Vector3:
	return Vector3(d.z, 0, -d.x)


## A point `distance` out along an arm, shifted into the left-hand lane
func _lane_offset(arm: Vector3, distance: float, heading: Vector3) -> Vector3:
	return arm * distance + _left_of(heading) * LANE + Vector3(0, CAR_Y, 0)


func _stop_point(approach: String) -> Vector3:
	return _lane_offset(ARM_OUTWARD[approach], STOP_LINE, _approach_direction(approach))


func _lane_yaw(approach: String) -> float:
	var d := _approach_direction(approach)
	return rad_to_deg(atan2(d.x, d.z))


func _lane_point(approach: String, back: float) -> Vector3:
	return _stop_point(approach) - _approach_direction(approach) * back


func _back_of(approach: String, pos: Vector3) -> float:
	return (_stop_point(approach) - pos).dot(_approach_direction(approach))


## Outbound lane on the side the car leaves by, again keeping to the left.
func _outbound_point(side: String) -> Vector3:
	return _lane_offset(ARM_OUTWARD[side], EXIT_DIST, ARM_OUTWARD[side])


func _bezier(p0: Vector3, p1: Vector3, p2: Vector3, t: float) -> Vector3:
	var inv := 1.0 - t
	return p0 * (inv * inv) + p1 * (2.0 * inv * t) + p2 * (t * t)


## Where the approach lane meets the junction box
func _entry_edge(approach: String) -> Vector3:
	return _lane_offset(ARM_OUTWARD[approach], JUNCTION_HALF, _approach_direction(approach))


## Where the outbound lane leaves the junction box
func _exit_edge(side: String) -> Vector3:
	return _lane_offset(ARM_OUTWARD[side], JUNCTION_HALF, ARM_OUTWARD[side])


## Where the inbound and outbound lane centrelines meet
func _corner(inner: Vector3, d_in: Vector3, outer: Vector3, d_out: Vector3) -> Vector3:
	var l_out := _left_of(d_out)
	var t: float = (outer - inner).dot(l_out) / d_in.dot(l_out)
	return inner + d_in * t


## Straight up to the junction, turn inside it, then straight out again.
## Turning only inside the box is what makes it read as a junction — one long
## curve to the horizon leaves cars still steering far down the exit road.
## Trucks and buses get a rounder, later apex so they do not cut the same
## corner a car would.
func _build_paths() -> void:
	for approach in APPROACHES:
		for movement in MOVEMENTS:
			var key := _key(approach, movement)
			canonical_paths[key] = _make_turn_points(approach, movement, 0.0)
			conflict_samples[key] = _junction_samples(canonical_paths[key])
			for kind in ["truck", "bus"]:
				var widen := _turn_widen(kind, movement)
				turn_paths[key + ":" + kind] = _make_turn_points(approach, movement, widen)


func _turn_widen(kind: String, movement: String) -> float:
	var w := float(KIND_TURN_WIDEN.get(kind, 0.0))
	if movement == "straight":
		return 0.0
	if movement == "right":
		return minf(0.72, w * 1.35)
	return w


func _make_turn_points(approach: String, movement: String, widen: float) -> Array:
	var stop: Vector3 = _stop_point(approach)
	var side: String = TURN_DESTINATION[approach][movement]
	var far: Vector3 = _outbound_point(side)
	if movement == "straight":
		return [stop, far]
	var d_in := _approach_direction(approach)
	var d_out: Vector3 = ARM_OUTWARD[side]
	var inner := _entry_edge(approach) + d_in * (widen * 2.4)
	var outer := _exit_edge(side) + d_out * (widen * 2.4)
	var ctrl := _corner(
		_entry_edge(approach), d_in, _exit_edge(side), d_out
	)
	ctrl = ctrl.lerp(Vector3(0.0, ctrl.y, 0.0), widen)
	var points: Array = [stop, inner]
	var samples := ARC_SAMPLES + int(round(widen * 12.0))
	for i in range(1, samples + 1):
		points.append(_bezier(inner, ctrl, outer, float(i) / float(samples)))
	points.append(far)
	return points


func _path_for(v: Dictionary) -> Array:
	var key := String(v["key"])
	var kind := String(v.get("kind", "car"))
	var stored := key + ":" + kind
	if turn_paths.has(stored):
		return turn_paths[stored]
	return canonical_paths[key]


## Resample at a fixed spacing and keep only the part inside the junction, so a
## crossing can never slip between two widely spaced points.
func _junction_samples(points: Array) -> Array:
	var out: Array = []
	for i in range(1, points.size()):
		var a: Vector3 = points[i - 1]
		var b: Vector3 = points[i]
		var steps: int = maxi(int(a.distance_to(b) / DENSIFY_SPACING), 1)
		for step in range(steps + 1):
			var p: Vector3 = a.lerp(b, float(step) / float(steps))
			if _in_junction(p):
				out.append(p)
	return out


func _key(approach: String, movement: String) -> String:
	return approach + ":" + movement


func _in_junction(p: Vector3) -> bool:
	var margin := JUNCTION_HALF + 1.2
	return absf(p.x) < margin and absf(p.z) < margin


## Do two movements cross inside the junction? Sampled once, then cached.
func _keys_conflict(key_a: String, key_b: String) -> bool:
	if key_a == key_b:
		return false
	if key_a.substr(0, 1) == key_b.substr(0, 1):
		return false  # same approach: handled by the follow-the-leader gap instead
	var cache_key := key_a + "|" + key_b
	if conflict_cache.has(cache_key):
		return bool(conflict_cache[cache_key])
	var result := false
	for pa in conflict_samples[key_a]:
		for pb in conflict_samples[key_b]:
			if (pa as Vector3).distance_to(pb as Vector3) < CONFLICT_RADIUS:
				result = true
				break
		if result:
			break
	conflict_cache[cache_key] = result
	conflict_cache[key_b + "|" + key_a] = result
	return result


# ---------------------------------------------------------------------------
# Path following
# ---------------------------------------------------------------------------

func _make_cumulative(points: Array) -> Array:
	var cum := [0.0]
	for i in range(1, points.size()):
		cum.append(float(cum[i - 1]) + (points[i] as Vector3).distance_to(points[i - 1]))
	return cum


func _point_at(points: Array, cum: Array, s: float) -> Vector3:
	var total: float = float(cum[cum.size() - 1])
	var d: float = clampf(s, 0.0, total)
	for i in range(1, cum.size()):
		if d <= float(cum[i]):
			var seg: float = float(cum[i]) - float(cum[i - 1])
			var t: float = 0.0 if seg <= 0.0 else (d - float(cum[i - 1])) / seg
			return (points[i - 1] as Vector3).lerp(points[i] as Vector3, t)
	return points[points.size() - 1]


func _dir_at(points: Array, cum: Array, s: float) -> Vector3:
	var total: float = float(cum[cum.size() - 1])
	var d: float = clampf(s, 0.0, total)
	for i in range(1, cum.size()):
		if d <= float(cum[i]):
			return ((points[i] as Vector3) - (points[i - 1] as Vector3)).normalized()
	return ((points[points.size() - 1] as Vector3) - (points[points.size() - 2] as Vector3)).normalized()


## Position and yaw at arc-length s. Long vehicles aim along their wheelbase
## so the body sweeps the corner instead of pivoting on its centre.
func _pose_at(v: Dictionary, s: float) -> Array:
	var points: Array = v["poly"]
	var cum: Array = v["cum"]
	var total := float(v["total"])
	var pos := _point_at(points, cum, s)
	var dir := _dir_at(points, cum, s)
	var wb := float(KIND_WHEELBASE.get(String(v.get("kind", "car")), 0.0))
	if wb > 0.8:
		var ahead := _point_at(points, cum, minf(s + wb * 0.62, total))
		var behind := _point_at(points, cum, maxf(s - wb * 0.38, 0.0))
		var chord := ahead - behind
		if chord.length() > 0.08:
			dir = chord
			var t := clampf(_half_len(v) / wb, 0.34, 0.58)
			pos = behind.lerp(ahead, t)
			pos.y = CAR_Y
	var yaw := 0.0
	if dir.length() > 0.001:
		yaw = atan2(dir.x, dir.z)
	return [pos, yaw]


# ---------------------------------------------------------------------------
# Scene
# ---------------------------------------------------------------------------

func _build_environment() -> void:
	world = Node3D.new()
	add_child(world)

	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, 30, 0)
	sun.light_energy = 1.15
	sun.shadow_enabled = true
	world.add_child(sun)

	var ambient := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.47, 0.71, 0.9)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.55, 0.55, 0.6)
	env.ambient_light_energy = 0.6
	ambient.environment = env
	world.add_child(ambient)

	var asphalt := Color(0.17, 0.17, 0.19)
	world.add_child(_box(
		Vector3(GROUND_SIZE, 0.4, GROUND_SIZE), Vector3(0, -0.2, 0), Color(0.33, 0.42, 0.28)
	))
	world.add_child(_box(Vector3(ROAD_HALF * 2, 0.35, ROAD_LENGTH), Vector3(0, 0.15, 0), asphalt))
	world.add_child(_box(Vector3(ROAD_LENGTH, 0.35, ROAD_HALF * 2), Vector3(0, 0.15, 0), asphalt))
	world.add_child(_box(
		Vector3(JUNCTION_HALF * 2, 0.36, JUNCTION_HALF * 2), Vector3(0, 0.16, 0),
		Color(0.21, 0.21, 0.23)
	))

	_build_markings()
	_build_kerbs_and_buildings()
	_build_signals()

	cars_root = Node3D.new()
	world.add_child(cars_root)

	var pivot := Node3D.new()
	add_child(pivot)
	cam = Camera3D.new()
	cam.current = true
	cam.fov = 52
	pivot.add_child(cam)
	_update_camera()


func _build_markings() -> void:
	var white := Color(0.88, 0.88, 0.86)
	var y := 0.37
	# Dashed centrelines on all four arms
	var start: float = JUNCTION_HALF + 1.5
	while start < ROAD_LENGTH * 0.5:
		world.add_child(_box(Vector3(0.18, 0.02, 1.6), Vector3(0, y, start), white))
		world.add_child(_box(Vector3(0.18, 0.02, 1.6), Vector3(0, y, -start), white))
		world.add_child(_box(Vector3(1.6, 0.02, 0.18), Vector3(start, y, 0), white))
		world.add_child(_box(Vector3(1.6, 0.02, 0.18), Vector3(-start, y, 0), white))
		start += 3.4
	# Stop lines spanning the full inbound lane, just in front of a stopped car
	for a in APPROACHES:
		var heading := _approach_direction(a)
		var at := _lane_offset(ARM_OUTWARD[a], STOP_LINE - 1.5, heading)
		at.y = y
		var across: bool = absf(heading.x) > 0.5
		var size := Vector3(0.3, 0.02, ROAD_HALF) if across else Vector3(ROAD_HALF, 0.02, 0.3)
		world.add_child(_box(size, at, white))


func _build_kerbs_and_buildings() -> void:
	var kerb := Color(0.62, 0.62, 0.6)
	var pave := Color(0.54, 0.54, 0.51)
	var building_cols := [
		Color(0.72, 0.66, 0.58), Color(0.60, 0.64, 0.70),
		Color(0.70, 0.58, 0.52), Color(0.58, 0.66, 0.60),
		Color(0.78, 0.72, 0.64), Color(0.55, 0.58, 0.62),
		Color(0.68, 0.62, 0.55), Color(0.64, 0.70, 0.68),
		Color(0.74, 0.60, 0.50), Color(0.52, 0.56, 0.60),
		Color(0.80, 0.76, 0.70), Color(0.48, 0.52, 0.50),
		Color(0.66, 0.58, 0.48), Color(0.58, 0.62, 0.66),
	]
	var corners := [Vector2(1, 1), Vector2(1, -1), Vector2(-1, 1), Vector2(-1, -1)]
	for i in range(corners.size()):
		var c: Vector2 = corners[i]
		var cx: float = c.x * (ROAD_HALF + 5.0)
		var cz: float = c.y * (ROAD_HALF + 5.0)
		# pavement block
		world.add_child(_box(Vector3(10, 0.5, 10), Vector3(cx, 0.2, cz), kerb))
		# shop on the corner, set back from the carriageway
		var h: float = 5.0 + float(i) * 2.0
		_place_building(
			Vector3(c.x * (ROAD_HALF + 7.0), 0.0, c.y * (ROAD_HALF + 7.0)),
			Vector3(6, h, 6),
			building_cols[i],
			false
		)
		# Two more walk-ups behind each corner so the default camera isn't four lonely boxes
		_place_building(
			Vector3(c.x * 17.5, 0.0, c.y * 23.0),
			Vector3(7.2, 7.0 + float(i), 8.4),
			building_cols[(i + 3) % building_cols.size()],
			false
		)
		_place_building(
			Vector3(c.x * 23.5, 0.0, c.y * 16.5),
			Vector3(8.0, 6.0 + float((i + 1) % 4), 6.8),
			building_cols[(i + 5) % building_cols.size()],
			false
		)

	# Continuous pavement along each arm so the four corner slabs don't sit alone
	var pave_w := 3.4
	var pave_x := ROAD_HALF + pave_w * 0.5
	world.add_child(_box(Vector3(pave_w, 0.28, ROAD_LENGTH), Vector3(pave_x, 0.12, 0), pave))
	world.add_child(_box(Vector3(pave_w, 0.28, ROAD_LENGTH), Vector3(-pave_x, 0.12, 0), pave))
	world.add_child(_box(Vector3(ROAD_LENGTH, 0.28, pave_w), Vector3(0, 0.12, pave_x), pave))
	world.add_child(_box(Vector3(ROAD_LENGTH, 0.28, pave_w), Vector3(0, 0.12, -pave_x), pave))

	_build_city_blocks(building_cols)


## Fill the four quadrants with apartments, shops and a few taller towers so the
## junction sits in a neighbourhood instead of four boxes on an empty field.
## Layout is seeded, so the skyline is the same every time the demo opens.
func _build_city_blocks(palette: Array) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 20260927

	# Shop fronts along each arm — these are what you actually see from the junction
	_fill_roadside_shops(rng, palette)
	# Close in: two-to-four storey shops and walk-ups, tight to the junction
	_fill_building_ring(rng, palette, 24.0, 68.0, 15.0, 5.0, 14.0, 0.10)
	# Mid: typical city apartment blocks, mixed with a few taller ones
	_fill_building_ring(rng, palette, 70.0, 140.0, 22.0, 8.0, 32.0, 0.18)
	# Far: taller slabs so orbiting still has a skyline, not a grass horizon
	_fill_building_ring(rng, palette, 145.0, 230.0, 28.0, 14.0, 52.0, 0.28)

	# A handful of extra-tall towers, pushed back so they don't dwarf the junction
	for i in range(14):
		var ang := rng.randf_range(0.0, TAU)
		var rad := rng.randf_range(160.0, 235.0)
		var pos := Vector3(cos(ang) * rad, 0.0, sin(ang) * rad)
		var size := Vector3(
			rng.randf_range(9.0, 16.0),
			rng.randf_range(32.0, 62.0),
			rng.randf_range(9.0, 16.0)
		)
		if _building_hits_road(pos, size * 0.5):
			continue
		_place_building(pos, size, palette[rng.randi() % palette.size()], rng.randf() < 0.55)


func _fill_roadside_shops(rng: RandomNumberGenerator, palette: Array) -> void:
	var along := 24.0
	while along < 190.0:
		for sign_along in [-1.0, 1.0]:
			var depth := rng.randf_range(6.5, 9.5)
			var front := rng.randf_range(8.0, 13.0)
			var h := rng.randf_range(4.8, 10.5)
			var inset := ROAD_HALF + 4.2 + depth * 0.5
			for side in [-1.0, 1.0]:
				if rng.randf() < 0.10:
					continue
				var col: Color = palette[rng.randi() % palette.size()]
				col = col.lightened(rng.randf_range(-0.05, 0.06))
				var by_ns := Vector3(side * inset, 0.0, sign_along * along)
				var ns_size := Vector3(depth, h, front)
				if not _building_hits_road(by_ns, ns_size * 0.5):
					_place_building(by_ns, ns_size, col, false)
				var by_ew := Vector3(sign_along * along, 0.0, side * inset)
				var ew_size := Vector3(front, h * rng.randf_range(0.85, 1.15), depth)
				if not _building_hits_road(by_ew, ew_size * 0.5):
					_place_building(by_ew, ew_size, col.lightened(rng.randf_range(-0.04, 0.04)), false)
		along += rng.randf_range(12.5, 16.5)


func _fill_building_ring(
	rng: RandomNumberGenerator, palette: Array,
	inner: float, outer: float, cell: float,
	h_min: float, h_max: float, skip: float
) -> void:
	for sx in [-1.0, 1.0]:
		for sz in [-1.0, 1.0]:
			var x := inner
			var row := 0
			while x < outer:
				var z := inner + (cell * 0.45 if row % 2 == 1 else 0.0)
				while z < outer:
					if rng.randf() >= skip:
						var w := rng.randf_range(cell * 0.40, cell * 0.82)
						var d := rng.randf_range(cell * 0.40, cell * 0.82)
						var h := rng.randf_range(h_min, h_max)
						# Occasional wider, lower commercial shed in the mid/far rings
						if cell > 18.0 and rng.randf() < 0.10:
							w = rng.randf_range(cell * 0.7, cell * 0.95)
							d = rng.randf_range(cell * 0.55, cell * 0.85)
							h = rng.randf_range(h_min, minf(h_max, h_min + 6.0))
						var pos := Vector3(
							sx * (x + rng.randf_range(-3.4, 3.4)),
							0.0,
							sz * (z + rng.randf_range(-3.4, 3.4))
						)
						var size := Vector3(w, h, d)
						if not _building_hits_road(pos, size * 0.5):
							var col: Color = palette[rng.randi() % palette.size()]
							col = col.lightened(rng.randf_range(-0.07, 0.08))
							_place_building(pos, size, col, rng.randf() < 0.35)
					z += cell
				x += cell
				row += 1


## True if the footprint would sit on the tarmac or the pavement strip.
func _building_hits_road(pos: Vector3, half: Vector3) -> bool:
	var pad := 3.6
	var on_ns := absf(pos.x) - half.x < ROAD_HALF + pad
	var on_ew := absf(pos.z) - half.z < ROAD_HALF + pad
	return on_ns or on_ew


func _place_building(pos: Vector3, size: Vector3, col: Color, extras: bool) -> void:
	var h := size.y
	world.add_child(_box(size, Vector3(pos.x, h * 0.5, pos.z), col))
	var roof := Color(col.r * 0.70, col.g * 0.70, col.b * 0.73)
	world.add_child(_box(
		Vector3(size.x * 0.94, 0.32, size.z * 0.94),
		Vector3(pos.x, h + 0.14, pos.z),
		roof
	))
	if not extras:
		return
	# Terrace room or tank — the silhouette that makes a box read as an apartment
	if size.y > 8.0:
		var th := clampf(size.y * 0.16, 1.6, 5.5)
		world.add_child(_box(
			Vector3(size.x * 0.42, th, size.z * 0.40),
			Vector3(pos.x + size.x * 0.12, h + 0.30 + th * 0.5, pos.z - size.z * 0.08),
			col.darkened(0.08)
		))
	if size.y > 10.0:
		world.add_child(_box(
			Vector3(1.1, 1.3, 1.1),
			Vector3(pos.x - size.x * 0.22, h + 0.95, pos.z + size.z * 0.18),
			Color(0.42, 0.44, 0.46)
		))


func _build_signals() -> void:
	# Three-aspect head on the left kerb of each approach, facing its own drivers
	for a in APPROACHES:
		var heading := _approach_direction(a)
		var base: Vector3 = (
			(ARM_OUTWARD[a] as Vector3) * (STOP_LINE - 0.6)
			+ _left_of(heading) * (ROAD_HALF + 0.9)
		)
		# Lamps sit on the face pointing back at the traffic that obeys them
		var facing: Vector3 = -heading * 0.3
		world.add_child(_box(Vector3(0.28, 4.2, 0.28), base + Vector3(0, 2.1, 0), Color(0.09, 0.09, 0.09)))
		world.add_child(_box(Vector3(0.9, 2.3, 0.5), base + Vector3(0, 4.4, 0), Color(0.13, 0.13, 0.14)))
		var aspects := {}
		var heights := {"red": 5.05, "amber": 4.4, "green": 3.75}
		for aspect in heights.keys():
			var at := base + facing + Vector3(0, float(heights[aspect]), 0)
			var lamp := _sphere(0.5, at, Color(0.1, 0.1, 0.1))
			world.add_child(lamp)
			aspects[aspect] = lamp
		light_meshes[a] = aspects
		# Letter matches the HUD row, so a green head is obviously that approach
		var tag := Label3D.new()
		tag.text = a
		tag.font_size = 64
		tag.pixel_size = 0.035
		tag.position = base + Vector3(0, 6.35, 0)
		tag.modulate = Color(0.95, 0.95, 0.9)
		tag.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		tag.no_depth_test = true
		world.add_child(tag)


func _box(size: Vector3, pos: Vector3, col: Color) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	mi.mesh = mesh
	mi.position = pos
	var mat := StandardMaterial3D.new()
	mat.albedo_color = col
	mi.material_override = mat
	return mi


func _add_box(parent: Node3D, size: Vector3, pos: Vector3, col: Color) -> MeshInstance3D:
	var mi := _box(size, pos, col)
	parent.add_child(mi)
	return mi


func _add_lamp(parent: Node3D, size: Vector3, pos: Vector3, col: Color) -> void:
	var mi := _add_box(parent, size, pos, col)
	var mat: StandardMaterial3D = mi.material_override
	mat.emission_enabled = true
	mat.emission = col
	mat.emission_energy_multiplier = 1.35


func _add_wheel(parent: Node3D, pos: Vector3, radius: float, width: float) -> void:
	var tyre := MeshInstance3D.new()
	var tyre_mesh := CylinderMesh.new()
	tyre_mesh.top_radius = radius
	tyre_mesh.bottom_radius = radius
	tyre_mesh.height = width
	tyre_mesh.radial_segments = 10
	tyre.mesh = tyre_mesh
	tyre.position = pos
	tyre.rotation_degrees = Vector3(0, 0, 90)
	var tyre_mat := StandardMaterial3D.new()
	tyre_mat.albedo_color = Color(0.07, 0.07, 0.08)
	tyre.material_override = tyre_mat
	parent.add_child(tyre)
	var hub := MeshInstance3D.new()
	var hub_mesh := CylinderMesh.new()
	hub_mesh.top_radius = radius * 0.4
	hub_mesh.bottom_radius = radius * 0.4
	hub_mesh.height = width + 0.05
	hub_mesh.radial_segments = 8
	hub.mesh = hub_mesh
	hub.position = pos
	hub.rotation_degrees = Vector3(0, 0, 90)
	var hub_mat := StandardMaterial3D.new()
	hub_mat.albedo_color = Color(0.38, 0.38, 0.4)
	hub.material_override = hub_mat
	parent.add_child(hub)


func _add_axle(parent: Node3D, z: float, half_track: float, radius: float, width: float) -> void:
	# Local y puts the tyre on the tarmac (road top is ~0.3 m below the node).
	var y := -0.29 + radius
	_add_wheel(parent, Vector3(half_track, y, z), radius, width)
	_add_wheel(parent, Vector3(-half_track, y, z), radius, width)


func _sphere(diameter: float, pos: Vector3, col: Color) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var mesh := SphereMesh.new()
	mesh.radius = diameter * 0.5
	mesh.height = diameter
	mi.mesh = mesh
	mi.position = pos
	var mat := StandardMaterial3D.new()
	mat.albedo_color = col
	mat.emission_enabled = true
	mat.emission = col
	mat.emission_energy_multiplier = 1.6
	mi.material_override = mat
	return mi


func _make_car_mesh(movement: String, kind: String = "car") -> MeshInstance3D:
	match kind:
		"truck":
			return _make_truck_mesh(movement)
		"bus":
			return _make_bus_mesh(movement)
		_:
			pass
	var col: Color = car_cols[car_colour_i % car_cols.size()]
	car_colour_i += 1
	var body := _box(Vector3(1.5, 0.62, 2.9), Vector3.ZERO, col)
	var cabin := _box(Vector3(1.28, 0.5, 1.35), Vector3.ZERO, Color(0.1, 0.12, 0.16))
	body.add_child(cabin)
	cabin.position = Vector3(0, 0.5, -0.1)
	_attach_roof_arrow(body, Vector3(0, 0.88, -0.1), movement)
	return body


## Cab-over goods truck: high cabin at the front, cargo box behind, gap in between.
## Sized against the 2.9 m car so it reads as a medium truck, not a second bus.
func _make_truck_mesh(movement: String) -> MeshInstance3D:
	var cab_col := Color(0.78, 0.28, 0.12)
	var cargo_col := Color(0.84, 0.80, 0.70)
	var dark := Color(0.16, 0.16, 0.18)
	var glass := Color(0.12, 0.2, 0.3)
	var body := _box(Vector3(0.04, 0.04, 0.04), Vector3.ZERO, dark)
	_add_box(body, Vector3(1.48, 0.16, 4.85), Vector3(0, 0.04, -0.08), dark)
	_add_box(body, Vector3(1.78, 0.22, 0.24), Vector3(0, -0.1, 2.4), Color(0.28, 0.28, 0.3))
	_add_box(body, Vector3(1.72, 1.22, 1.48), Vector3(0, 0.62, 1.62), cab_col)
	_add_box(body, Vector3(1.55, 0.08, 1.35), Vector3(0, 1.28, 1.62), dark)
	_add_box(body, Vector3(1.42, 0.5, 0.07), Vector3(0, 0.78, 2.34), glass)
	_add_box(body, Vector3(0.06, 0.36, 0.72), Vector3(0.87, 0.78, 1.62), glass)
	_add_box(body, Vector3(0.06, 0.36, 0.72), Vector3(-0.87, 0.78, 1.62), glass)
	_add_box(body, Vector3(1.05, 0.36, 0.07), Vector3(0, 0.22, 2.34), Color(0.1, 0.1, 0.11))
	_add_lamp(body, Vector3(0.24, 0.14, 0.07), Vector3(0.52, 0.06, 2.42), Color(0.95, 0.92, 0.72))
	_add_lamp(body, Vector3(0.24, 0.14, 0.07), Vector3(-0.52, 0.06, 2.42), Color(0.95, 0.92, 0.72))
	_add_box(body, Vector3(1.76, 1.38, 2.85), Vector3(0, 0.74, -0.95), cargo_col)
	_add_box(body, Vector3(1.8, 0.08, 2.88), Vector3(0, 1.46, -0.95), dark)
	_add_box(body, Vector3(0.07, 1.1, 2.55), Vector3(0.89, 0.7, -0.95), Color(0.7, 0.66, 0.56))
	_add_box(body, Vector3(0.07, 1.1, 2.55), Vector3(-0.89, 0.7, -0.95), Color(0.7, 0.66, 0.56))
	_add_box(body, Vector3(1.4, 1.05, 0.06), Vector3(0, 0.7, -2.36), Color(0.55, 0.5, 0.42))
	_add_lamp(body, Vector3(0.2, 0.12, 0.06), Vector3(0.62, 0.1, -2.4), Color(0.85, 0.12, 0.1))
	_add_lamp(body, Vector3(0.2, 0.12, 0.06), Vector3(-0.62, 0.1, -2.4), Color(0.85, 0.12, 0.1))
	_add_axle(body, 1.58, 0.84, 0.34, 0.26)
	_add_axle(body, -0.55, 0.84, 0.36, 0.3)
	_add_axle(body, -1.95, 0.84, 0.36, 0.3)
	_attach_roof_arrow(body, Vector3(0, 1.42, 1.62), movement)
	return body


## City bus: coach body against the car, not a 12 m brick in a 10 m box.
func _make_bus_mesh(movement: String) -> MeshInstance3D:
	var yellow := Color(0.93, 0.78, 0.12)
	var stripe := Color(0.72, 0.14, 0.12)
	var glass := Color(0.12, 0.2, 0.32)
	var dark := Color(0.14, 0.14, 0.16)
	var body := _box(Vector3(0.04, 0.04, 0.04), Vector3.ZERO, yellow)
	_add_box(body, Vector3(1.92, 1.55, 6.15), Vector3(0, 0.58, 0), yellow)
	_add_box(body, Vector3(1.98, 0.16, 6.1), Vector3(0, 0.14, 0), stripe)
	_add_box(body, Vector3(1.98, 0.48, 5.15), Vector3(0, 0.92, -0.12), glass)
	var z := -2.35
	while z < 2.35:
		_add_box(body, Vector3(2.0, 0.48, 0.1), Vector3(0, 0.92, z), yellow)
		z += 0.78
	_add_box(body, Vector3(1.78, 0.1, 6.0), Vector3(0, 1.4, 0), dark)
	_add_box(body, Vector3(1.62, 0.68, 0.07), Vector3(0, 0.82, 3.05), glass)
	_add_box(body, Vector3(1.32, 0.18, 0.07), Vector3(0, 1.28, 3.08), Color(0.06, 0.06, 0.08))
	_add_box(body, Vector3(1.92, 0.2, 0.24), Vector3(0, -0.12, 2.98), dark)
	_add_lamp(body, Vector3(0.28, 0.14, 0.07), Vector3(0.62, 0.06, 3.08), Color(0.95, 0.92, 0.72))
	_add_lamp(body, Vector3(0.28, 0.14, 0.07), Vector3(-0.62, 0.06, 3.08), Color(0.95, 0.92, 0.72))
	_add_box(body, Vector3(1.55, 0.48, 0.07), Vector3(0, 0.88, -3.05), glass)
	_add_lamp(body, Vector3(0.24, 0.14, 0.06), Vector3(0.64, 0.1, -3.08), Color(0.85, 0.12, 0.1))
	_add_lamp(body, Vector3(0.24, 0.14, 0.06), Vector3(-0.64, 0.1, -3.08), Color(0.85, 0.12, 0.1))
	_add_box(body, Vector3(0.07, 1.05, 1.0), Vector3(-0.98, 0.32, 1.35), Color(0.18, 0.18, 0.2))
	_add_axle(body, 2.05, 0.9, 0.36, 0.28)
	_add_axle(body, 0.15, 0.9, 0.36, 0.28)
	_add_axle(body, -2.15, 0.9, 0.36, 0.28)
	_attach_roof_arrow(body, Vector3(0, 1.55, 0.35), movement)
	return body


func _attach_roof_arrow(body: Node3D, pos: Vector3, movement: String) -> void:
	var arrow := _roof_arrow()
	arrow.name = "roof_arrow"
	body.add_child(arrow)
	arrow.position = pos
	arrow.rotation_degrees = Vector3(0, float(ARROW_YAW.get(movement, 0.0)), 0)


## A flat arrow pointing along +Z (the front of the car). Thickness is small so it
## reads as a marking, not as extra bodywork.
func _roof_arrow() -> MeshInstance3D:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var white := Color(0.98, 0.98, 0.95)
	# Outline first, slightly larger and darker, so the shape holds against a
	# pale car and against the sky
	_arrow_prism(st, 1.18, Color(0.08, 0.08, 0.1), 0.0)
	_arrow_prism(st, 1.0, white, 0.02)
	st.generate_normals()
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.emission_enabled = true
	mat.emission = Color(0.85, 0.85, 0.82)
	mat.emission_energy_multiplier = 0.55
	mi.material_override = mat
	return mi


func _arrow_prism(st: SurfaceTool, scale: float, col: Color, lift: float) -> void:
	## Shaft from z=-0.42 to z=0.08, head from there to z=0.52
	var hw := 0.13 * scale
	var hh := 0.40 * scale
	var z0 := -0.42 * scale
	var z1 := 0.08 * scale
	var z2 := 0.52 * scale
	var y0 := lift
	var y1 := lift + 0.10
	var top := [
		Vector3(-hw, y1, z0), Vector3(hw, y1, z0), Vector3(hw, y1, z1), Vector3(-hw, y1, z1),
		Vector3(-hh, y1, z1), Vector3(hh, y1, z1), Vector3(0, y1, z2),
	]
	var bot := [
		Vector3(-hw, y0, z0), Vector3(hw, y0, z0), Vector3(hw, y0, z1), Vector3(-hw, y0, z1),
		Vector3(-hh, y0, z1), Vector3(hh, y0, z1), Vector3(0, y0, z2),
	]
	# Top faces (looking down): shaft quad + head triangle
	_tri(st, top[0], top[1], top[2], col)
	_tri(st, top[0], top[2], top[3], col)
	_tri(st, top[4], top[5], top[6], col)
	# Underside, winding reversed
	_tri(st, bot[0], bot[2], bot[1], col)
	_tri(st, bot[0], bot[3], bot[2], col)
	_tri(st, bot[4], bot[6], bot[5], col)


func _tri(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, col: Color) -> void:
	st.set_color(col)
	st.add_vertex(a)
	st.set_color(col)
	st.add_vertex(b)
	st.set_color(col)
	st.add_vertex(c)


# ---------------------------------------------------------------------------
# HUD
# ---------------------------------------------------------------------------

## A dark rounded card to group readouts, so the text is legible whatever the cars
## behind it happen to be doing.
func _card(parent: Node) -> VBoxContainer:
	var style := StyleBoxFlat.new()
	style.bg_color = Color(0.05, 0.06, 0.08, 0.84)
	style.border_color = Color(1, 1, 1, 0.13)
	style.set_border_width_all(1)
	style.set_corner_radius_all(10)
	style.set_content_margin_all(12)
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", style)
	parent.add_child(panel)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 5)
	panel.add_child(box)
	return box


func _label(parent: Node, text: String, size: int, colour: Color) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", colour)
	parent.add_child(l)
	return l


## Hover the term and a short meaning appears next to it. Labels ignore the mouse
## unless told not to, which is why the first version of this never fired.
func _explain(node: Control, text: String) -> void:
	node.mouse_filter = Control.MOUSE_FILTER_STOP
	node.mouse_entered.connect(func(): _show_tip(node, text))
	node.mouse_exited.connect(func(): _hide_tip(node))


func _build_tip_bubble(layer: CanvasLayer) -> void:
	var style := StyleBoxFlat.new()
	style.bg_color = Color(0.08, 0.09, 0.12, 0.96)
	style.border_color = Color(0.45, 0.78, 1.00, 0.55)
	style.set_border_width_all(1)
	style.set_corner_radius_all(8)
	style.set_content_margin_all(10)
	tip_bubble = PanelContainer.new()
	tip_bubble.add_theme_stylebox_override("panel", style)
	tip_bubble.visible = false
	tip_bubble.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tip_bubble.z_index = 20
	layer.add_child(tip_bubble)
	tip_label = Label.new()
	tip_label.add_theme_font_size_override("font_size", 15)
	tip_label.add_theme_color_override("font_color", Color(0.92, 0.94, 0.96))
	tip_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	tip_label.custom_minimum_size.x = 280
	tip_bubble.add_child(tip_label)


func _show_tip(node: Control, text: String) -> void:
	if tip_bubble == null:
		return
	tip_owner = node
	tip_label.text = text
	tip_bubble.visible = true
	# Wait one frame so the bubble has a real size before we place it
	await get_tree().process_frame
	if tip_owner != node or not is_instance_valid(node):
		return
	var r := node.get_global_rect()
	var size := tip_bubble.size
	var view := get_viewport().get_visible_rect().size
	var pos := Vector2(r.position.x, r.position.y + r.size.y + 6)
	if pos.y + size.y > view.y - 8:
		pos.y = r.position.y - size.y - 6
	if pos.x + size.x > view.x - 8:
		pos.x = view.x - size.x - 8
	if pos.x < 8:
		pos.x = 8
	if pos.y < 8:
		pos.y = 8
	tip_bubble.position = pos


func _hide_tip(node: Control) -> void:
	if tip_owner != node:
		return
	tip_owner = null
	if tip_bubble != null:
		tip_bubble.visible = false


## "Caption   value" on one line, with the value returned so it can be updated
func _stat_row(parent: Node, caption: String, meaning: String = "") -> Label:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	parent.add_child(row)
	var cap := _label(row, caption, 15, COL_DIM)
	cap.custom_minimum_size.x = 104
	var value := _label(row, "", 15, Color.WHITE)
	if meaning != "":
		_explain(row, meaning)
	return value


## One headline number with its unit underneath, big enough to read from the back
## of a classroom
func _headline(parent: Node, caption: String, meaning: String = "") -> Label:
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 0)
	parent.add_child(box)
	var value := _label(box, "-", 38, Color.WHITE)
	_label(box, caption, 12, COL_DIM)
	if meaning != "":
		_explain(box, meaning)
	return value


func _spacer(parent: Node, horizontal: bool) -> void:
	var s := Control.new()
	s.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if horizontal:
		s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	else:
		s.size_flags_vertical = Control.SIZE_EXPAND_FILL
	parent.add_child(s)


## A row of toggle buttons where exactly one is held down, so the current setting is
## visible rather than something you have to remember pressing
func _button_row(parent: Node, caption: String, names: Array, handler: Callable, meanings: Array = [], labels: Array = []) -> Array:
	_label(parent, caption, 13, COL_DIM)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 4)
	parent.add_child(row)
	var group := ButtonGroup.new()
	var made: Array = []
	for i in range(names.size()):
		var b := Button.new()
		b.text = String(labels[i]) if i < labels.size() else String(names[i])
		b.toggle_mode = true
		b.button_group = group
		b.add_theme_font_size_override("font_size", 14)
		b.pressed.connect(handler.bind(i))
		if i < meanings.size() and String(meanings[i]) != "":
			_explain(b, String(meanings[i]))
		row.add_child(b)
		made.append(b)
	return made


func _build_hud() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	_build_tip_bubble(layer)

	# Anchored to the whole screen rather than placed at fixed pixel offsets, so the
	# readout still lands in the corners on a projector or a different laptop
	var root := MarginContainer.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.set_offsets_preset(Control.PRESET_FULL_RECT)
	root.add_theme_constant_override("margin_left", 14)
	root.add_theme_constant_override("margin_top", 14)
	root.add_theme_constant_override("margin_right", 14)
	root.add_theme_constant_override("margin_bottom", 14)
	# The overlay covers the whole window. If it eats the mouse, right-drag and
	# scroll never reach the camera — which is why orbit died when the HUD was
	# rebuilt as a full-screen layout.
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(root)

	var screen := VBoxContainer.new()
	screen.add_theme_constant_override("separation", 10)
	screen.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(screen)

	_build_panel_toggles(screen)

	# Takes all the height between the strip and the controls. The columns scroll
	# inside it, so turning every card on cannot push the controls off the screen.
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 10)
	top.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top.size_flags_vertical = Control.SIZE_EXPAND_FILL
	screen.add_child(top)

	# --- left: the junction being described, and what is running on it ---
	var left := VBoxContainer.new()
	left.add_theme_constant_override("separation", 10)
	left.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_column(top).add_child(left)
	hud_left = left

	_build_junction_card(left)

	var settings := _card(left)
	_label(settings, "PP TRAFFIC JUNCTION", 13, COL_ACCENT)
	var handed := _label(settings, "Drives on the left", 12, COL_DIM)
	_explain(handed, "India drives on the left, so a left turn is the easy one and a right turn has to cut across oncoming traffic.")
	lbl_strategy = _stat_row(settings, "Signals", "Which set of rules the traffic lights are using to decide when to stay green.")
	lbl_scenario = _stat_row(settings, "Traffic", "How many cars arrive. Chaos is more cars than the junction can ever clear, so the queues keep growing.")
	lbl_behaviour = _stat_row(settings, "Drivers", "What drivers do at a red light. Rule-following waits. Free-left filters lefts on red with give-way. Realistic adds a few long-wait red jumps.")
	lbl_load = _stat_row(settings, "Demand", "How full the busiest approach is, as a percentage of what one approach can actually discharge. Over 100% means the queue never stops growing.")
	_keep_panel("info", settings.get_parent() as Control, false)

	_spacer(top, true)

	# --- right: what is happening on it ---
	var right := VBoxContainer.new()
	right.add_theme_constant_override("separation", 10)
	right.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_column(top).add_child(right)
	hud_right = right

	var queues := _card(right)
	var qtitle := _label(queues, "QUEUE PER APPROACH", 13, COL_ACCENT)
	_explain(qtitle, "How many cars are waiting on each road into the junction. The coloured dot is that approach's traffic light.")
	for a in APPROACHES:
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 8)
		queues.add_child(row)
		# The signal colour sits next to the queue it controls, which is the pairing
		# that actually explains what you are looking at
		var dot := ColorRect.new()
		dot.custom_minimum_size = Vector2(15, 15)
		dot.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		row.add_child(dot)
		var name_label := _label(row, a, 15, Color.WHITE)
		name_label.custom_minimum_size.x = 18
		_explain(row, "Approach %s. The bar is the queue, the dot is the light: green go, red stop, amber about to change." % a)
		var fill := StyleBoxFlat.new()
		fill.bg_color = COL_GOOD
		fill.set_corner_radius_all(3)
		var track := StyleBoxFlat.new()
		track.bg_color = Color(1, 1, 1, 0.10)
		track.set_corner_radius_all(3)
		var bar := ProgressBar.new()
		bar.show_percentage = false
		bar.custom_minimum_size = Vector2(150, 15)
		bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		bar.min_value = 0
		bar.max_value = 10
		bar.add_theme_stylebox_override("fill", fill)
		bar.add_theme_stylebox_override("background", track)
		row.add_child(bar)
		var count := _label(row, "0", 15, Color.WHITE)
		count.custom_minimum_size.x = 116
		queue_rows[a] = {"bar": bar, "fill_style": fill, "count": count, "dot": dot}
	_keep_panel("queues", queues.get_parent() as Control, false)

	var results := _card(right)
	var rtitle := _label(results, "RESULTS SO FAR", 13, COL_ACCENT)
	_explain(rtitle, "Live numbers from this run. They update as cars wait and leave.")
	var numbers := HBoxContainer.new()
	numbers.add_theme_constant_override("separation", 26)
	results.add_child(numbers)
	big_wait = _headline(
		numbers, "average wait (s)",
		"Mean queue time, in simulated seconds. Every car that has joined a queue is included: cars still waiting, and cars already released. Time starts when a car joins the queue and stops when it is let into the junction. One second is one step of the model."
	)
	big_flow = _headline(
		numbers, "throughput (veh/hour)",
		"How many cars get through the junction, scaled up to an hour. Higher is better, as long as the queues are not growing."
	)
	lbl_wait_note = _label(results, "", 12, COL_DIM)
	_explain(
		lbl_wait_note,
		"Longest is the single longest queue time so far, still in seconds. Finished-only is the mean among cars already released — that is the number the Python graphs use. The headline above is larger because it also counts cars still in the queue."
	)
	lbl_right = _stat_row(
		results, "Right turns",
		"A right turn has to cut across oncoming traffic, so it takes longer and holds up the cars behind it. This is the wait for those cars."
	)
	lbl_red = _stat_row(
		results, "Ran a red",
		"Cars that entered on red. Free lefts only in Free-left / Realistic. Jumped right turns only in Realistic, after a long red. Rule-following should stay at zero."
	)
	lbl_giveway = _stat_row(
		results, "Gave way",
		"Cars that had a green (or a free left) but waited because another car was already on a crossing path. Stops them driving through each other."
	)
	lbl_phase = _stat_row(
		results, "Phase now",
		"Which pair of roads has green, and how many simulated seconds that green has already lasted. Fixed-time always runs 25 s. The other two cut or extend it."
	)
	lbl_turns = _stat_row(
		results, "Wait by turn",
		"Average wait of finished cars, split by left / straight / right. Right is usually highest because it crosses oncoming traffic and holds the lane."
	)
	lbl_mean_q = _stat_row(
		results, "Mean queue",
		"Average number of cars waiting per approach so far this run. Lower means the lights are clearing the junction more evenly."
	)
	_keep_panel("results", results.get_parent() as Control, true)

	_build_compare_card(right)
	_build_race_card(right)

	var graph_card := _card(right)
	var gtitle := _label(graph_card, "AVERAGE WAIT OVER TIME", 13, COL_ACCENT)
	_explain(gtitle, "The same live average wait (seconds), plotted over the last 90 simulated seconds. If you switch strategy, watch whether the line bends down.")
	spark_host = Control.new()
	spark_host.custom_minimum_size = Vector2(300, 64)
	graph_card.add_child(spark_host)
	spark_line = Line2D.new()
	spark_line.width = 2.0
	spark_line.default_color = COL_ACCENT
	spark_host.add_child(spark_line)
	_label(graph_card, "Live wait of the strategy you are watching", 11, COL_DIM)
	_keep_panel("graph", graph_card.get_parent() as Control, false)

	# --- bottom: clickable controls ---
	var bar_card := _card(screen)
	var controls := HBoxContainer.new()
	controls.add_theme_constant_override("separation", 18)
	bar_card.add_child(controls)

	# The help line sits under the first three columns, which are only two rows tall,
	# so it does not make the bar any taller
	var main_group := VBoxContainer.new()
	main_group.add_theme_constant_override("separation", 6)
	controls.add_child(main_group)
	var main_row := HBoxContainer.new()
	main_row.add_theme_constant_override("separation", 18)
	main_group.add_child(main_row)

	var strat_box := VBoxContainer.new()
	main_row.add_child(strat_box)
	strategy_buttons = _button_row(
		strat_box, "SIGNAL STRATEGY  (1 / 2 / 3)", STRATEGIES, _choose_strategy,
		[
			"Each direction gets a fixed amount of green, then it swaps. Simple, but it cannot react if one road is busier.",
			"Gives more green to the approach with the longer queue, within a minimum and a maximum. This is the adaptive one.",
			"Stays green while cars keep arriving, and cuts the phase if the gap between cars gets too long. Also adaptive, but it watches gaps instead of queue length.",
		]
	)

	var scen_box := VBoxContainer.new()
	main_row.add_child(scen_box)
	scenario_buttons = _button_row(
		scen_box, "TRAFFIC  (N / P / U / C)", SCENARIOS, _choose_scenario,
		[
			"Quiet traffic. About a third of what the junction can handle, so queues stay short.",
			"Busy but still within capacity. About half of what the junction can clear.",
			"One road is much busier than the others — the kind of lopsided peak you get when one approach feeds a larger road.",
			"More cars arrive than can ever leave. Queues grow for the whole run. This is where signal timing stops being enough.",
		]
	)

	var behav_box := VBoxContainer.new()
	main_row.add_child(behav_box)
	behaviour_buttons = _button_row(
		behav_box, "DRIVERS  (B)", BEHAVIOURS, _choose_behaviour,
		[
			"Green goes, red waits. Nobody enters on red. A left roof-arrow is a left turn on green, not a free left.",
			"Left turns may filter on red if the junction is clear. They give way to cars already in the box. Straight and right wait for green.",
			"Like Free-left, plus some right-turners who jump after waiting about 25 seconds on red. Not a recommendation — it is a simplified real-situation mix.",
		],
		BEHAVIOUR_LABELS
	)
	_label(
		main_group,
		"Right-mouse drag to orbit  •  scroll to zoom  •  R restarts  •  "
		+ "arrow on the roof: left, straight or right, the way that car is going",
		12, COL_DIM
	)

	var mix_box := VBoxContainer.new()
	mix_box.add_theme_constant_override("separation", 2)
	controls.add_child(mix_box)
	# The presets share the caption's line, so this column is one row shorter and the
	# bar leaves more of the screen to the junction
	var preset_row := HBoxContainer.new()
	preset_row.add_theme_constant_override("separation", 4)
	mix_box.add_child(preset_row)
	var mix_cap := _label(preset_row, "FLEET", 13, COL_DIM)
	mix_cap.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	for item in FLEET_PRESETS:
		var pb := Button.new()
		pb.text = String(item[0])
		pb.add_theme_font_size_override("font_size", 13)
		var mix: Dictionary = item[2]
		pb.pressed.connect(_set_fleet.bind(mix))
		preset_row.add_child(pb)
	_explain(preset_row, "Who is on the road. City is the default mix. Heavy makes queues much longer because trucks and buses take more green.")
	for kind in VEHICLE_KINDS:
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 4)
		mix_box.add_child(row)
		var minus := Button.new()
		minus.text = "–"
		minus.add_theme_font_size_override("font_size", 14)
		minus.pressed.connect(_nudge_mix.bind(kind, -0.05))
		row.add_child(minus)
		var name_l := _label(row, String(KIND_LABELS[kind]), 13, Color.WHITE)
		name_l.custom_minimum_size.x = 52
		var pct := _label(row, "0%", 13, COL_ACCENT)
		pct.custom_minimum_size.x = 40
		mix_value_labels[kind] = pct
		var plus := Button.new()
		plus.text = "+"
		plus.add_theme_font_size_override("font_size", 14)
		plus.pressed.connect(_nudge_mix.bind(kind, 0.05))
		row.add_child(plus)
		_explain(row, _mix_tip(kind))

	var time_box := VBoxContainer.new()
	controls.add_child(time_box)
	_label(time_box, "MIN GREEN  (adaptive lights)", 13, COL_DIM)
	var trow := HBoxContainer.new()
	trow.add_theme_constant_override("separation", 4)
	time_box.add_child(trow)
	var tminus := Button.new()
	tminus.text = "–"
	tminus.add_theme_font_size_override("font_size", 14)
	tminus.pressed.connect(_nudge_min_green.bind(-1))
	trow.add_child(tminus)
	lbl_min_green = _label(trow, "12 s", 14, Color.WHITE)
	lbl_min_green.custom_minimum_size.x = 48
	var tplus := Button.new()
	tplus.text = "+"
	tplus.add_theme_font_size_override("font_size", 14)
	tplus.pressed.connect(_nudge_min_green.bind(1))
	trow.add_child(tplus)
	_explain(trow, "Shortest green the adaptive methods will hold. Lower means they can flip sooner. The fixed timer ignores this. Does not restart the run.")

	_spacer(controls, true)

	var run_box := VBoxContainer.new()
	controls.add_child(run_box)
	_label(run_box, "RUN", 13, COL_DIM)
	var run_row := HBoxContainer.new()
	run_row.add_theme_constant_override("separation", 4)
	run_box.add_child(run_row)
	pause_button = Button.new()
	pause_button.text = "Pause"
	pause_button.add_theme_font_size_override("font_size", 14)
	pause_button.pressed.connect(func():
		paused = not paused
		_sync_buttons()
	)
	_explain(pause_button, "Freeze the run. The cars and the clock stop until you press it again.")
	run_row.add_child(pause_button)
	var restart := Button.new()
	restart.text = "Restart"
	restart.add_theme_font_size_override("font_size", 14)
	restart.pressed.connect(func():
		compare_frozen = false
		_clear_compare()
		_reset_sim()
	)
	_explain(restart, "Start a new run with a new random seed. The queues and the numbers reset.")
	run_row.add_child(restart)
	lbl_clock = _label(run_box, "", 12, COL_DIM)

	_keep_panel("controls", bar_card.get_parent() as Control, true)
	_no_focus(root)
	_apply_panel_visibility()
	_sync_buttons()


## A column of cards. It scrolls instead of growing past the controls bar.
func _column(parent: Node) -> ScrollContainer:
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_AUTO
	scroll.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(scroll)
	return scroll


## Buttons never take the keyboard focus. A focused button keeps Space for itself,
## and Space is the pause key.
func _no_focus(node: Node) -> void:
	if node is BaseButton:
		(node as BaseButton).focus_mode = Control.FOCUS_NONE
	for child in node.get_children():
		_no_focus(child)


## The thin strip at the top is always on screen. Everything else is optional.
func _build_panel_toggles(parent: Node) -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(row)
	hud_strip = row
	var show_cap := _label(row, "SHOW", 12, COL_DIM)
	show_cap.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_explain(show_cap, "Turn each card on or off so they are not all on screen at once. Hover any word in a card for what it means.")
	for item in [
		["Your junction", "junction", "Describe a junction you know. The junction on screen changes to match, and you can find out which signal method works best for it."],
		["Info", "info", "The current signal strategy, traffic level and driver mode."],
		["Queues", "queues", "How many cars are waiting on each approach, next to that road's light."],
		["Results", "results", "Average wait, throughput, and the other live numbers."],
		["Compare", "compare", "All three signal strategies on the same seed, side by side."],
		["Race", "race", "Watch all three signal methods run live on the same cars."],
		["Graph", "graph", "Average wait plotted over time."],
		["Controls", "controls", "Buttons to change strategy, traffic, drivers, and to pause or restart."],
	]:
		var b := Button.new()
		b.text = String(item[0])
		b.toggle_mode = true
		b.add_theme_font_size_override("font_size", 14)
		var key := String(item[1])
		b.pressed.connect(func():
			if hud_panels.has(key):
				(hud_panels[key] as Control).visible = b.button_pressed
				_apply_panel_visibility()
		)
		_explain(b, String(item[2]))
		row.add_child(b)
		hud_toggles[key] = b
	var hide_all := Button.new()
	hide_all.text = "Hide all"
	hide_all.add_theme_font_size_override("font_size", 14)
	_explain(hide_all, "Hide every card. The SHOW buttons stay, so you can bring a card back.")
	hide_all.pressed.connect(func():
		for key in hud_panels.keys():
			(hud_panels[key] as Control).visible = false
		_apply_panel_visibility()
	)
	row.add_child(hide_all)


func _keep_panel(key: String, panel: Control, start_on: bool) -> void:
	hud_panels[key] = panel
	panel.visible = start_on
	if hud_toggles.has(key):
		(hud_toggles[key] as Button).set_pressed_no_signal(start_on)


func _build_compare_card(parent: Node) -> void:
	var card := _card(parent)
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 10)
	card.add_child(head)
	var title := _label(head, "COMPARE SIGNALS", 13, COL_ACCENT)
	_explain(
		title,
		"Runs all three light-timing methods on the same cars, the same traffic level and the same driver mode, then puts the numbers next to each other. That is the actual comparison; watching one strategy at a time cannot do this."
	)
	var go := Button.new()
	go.text = "Compare all — same seed"
	go.add_theme_font_size_override("font_size", 14)
	_explain(go, "Replays this seed three times, once per strategy, for 180 simulated seconds. Instant. The live demo is not interrupted.")
	go.pressed.connect(_run_paired_compare)
	head.add_child(go)
	lbl_compare_note = _wrapped(
		card,
		"Press Compare all to put every strategy on this seed. Lower wait is better. Higher throughput is better.",
		12, COL_DIM
	)

	var grid := GridContainer.new()
	grid.columns = 4
	grid.add_theme_constant_override("h_separation", 12)
	grid.add_theme_constant_override("v_separation", 3)
	card.add_child(grid)
	_label(grid, "", 12, COL_DIM)
	for name in COMPARE_NAMES:
		var h := _label(grid, name, 12, COL_ACCENT)
		h.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		h.custom_minimum_size.x = 80

	var rows := [
		["wait", "Avg wait (s)", "Mean queue time of every car so far, including cars still waiting."],
		["done", "Finished wait (s)", "Mean wait of cars already released. This is the number the Python graphs use."],
		["long", "Longest (s)", "Worst single wait in that run."],
		["flow", "Throughput (veh/h)", "Cars through the junction, scaled to an hour. Higher is better."],
		["cars", "Cars through", "How many cars were released in those 180 seconds."],
		["queue", "Mean queue", "Average cars waiting per approach. Lower means the lights are clearing better."],
		["left", "Wait left (s)", "Finished-only wait for left-turning cars."],
		["straight", "Wait straight (s)", "Finished-only wait for cars going straight."],
		["right", "Wait right (s)", "Finished-only wait for right-turning cars. Usually the highest."],
		["green", "Time on green", "Share of time the lights were actually green rather than amber or all-red."],
		["swaps", "Phase changes", "How often the lights swapped. Queue-responsive swaps a lot in Chaos, which wastes time on amber."],
	]
	for row in rows:
		var cap := _label(grid, String(row[1]), 12, COL_DIM)
		_explain(cap, String(row[2]))
		var cells: Array = []
		for i in range(3):
			var cell := _label(grid, "—", 13, Color.WHITE)
			cell.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
			cells.append(cell)
		compare_cells[String(row[0])] = cells
	_keep_panel("compare", card.get_parent() as Control, false)


func _apply_panel_visibility() -> void:
	for key in hud_panels.keys():
		var on: bool = (hud_panels[key] as Control).visible
		if hud_toggles.has(key):
			(hud_toggles[key] as Button).set_pressed_no_signal(on)
	_show_column(hud_left, ["junction", "info"])
	_show_column(hud_right, ["queues", "results", "compare", "graph"])


func _show_column(column: Control, keys: Array) -> void:
	if column == null:
		return
	var any := false
	for key in keys:
		if hud_panels.has(key) and (hud_panels[key] as Control).visible:
			any = true
	column.visible = any
	(column.get_parent() as Control).visible = any


func _fmt_wait(seconds: float) -> String:
	return "%.1f" % seconds


func _compare_pack(snap: Dictionary) -> Dictionary:
	return {
		"wait": "%.1f" % float(snap["live_waiting_time_s"]),
		"done": "%.1f" % float(snap["average_waiting_time_s"]),
		"long": "%.1f" % float(snap["longest_waiting_time_s"]),
		"flow": "%.0f" % float(snap["throughput_vehicles_per_hour"]),
		"cars": "%d" % int(snap["vehicles_exited"]),
		"queue": "%.1f" % float(snap["mean_queue"]),
		"left": "%.1f" % float(snap["average_wait_left_s"]),
		"straight": "%.1f" % float(snap["average_wait_straight_s"]),
		"right": "%.1f" % float(snap["average_wait_right_s"]),
		"green": "%d%%" % int(round(float(snap["green_share"]) * 100.0)),
		"swaps": "%d" % int(snap["phase_changes"]),
	}


func _compare_raw(snap: Dictionary) -> Dictionary:
	return {
		"wait": float(snap["live_waiting_time_s"]),
		"done": float(snap["average_waiting_time_s"]),
		"long": float(snap["longest_waiting_time_s"]),
		"flow": float(snap["throughput_vehicles_per_hour"]),
		"cars": float(snap["vehicles_exited"]),
		"queue": float(snap["mean_queue"]),
		"left": float(snap["average_wait_left_s"]),
		"straight": float(snap["average_wait_straight_s"]),
		"right": float(snap["average_wait_right_s"]),
		"green": float(snap["green_share"]),
		"swaps": float(snap["phase_changes"]),
	}


func _fill_compare_column(i: int, snap: Dictionary) -> void:
	var pack: Dictionary = _compare_pack(snap)
	for key in pack.keys():
		if not compare_cells.has(key):
			continue
		var cell: Label = (compare_cells[key] as Array)[i]
		cell.text = String(pack[key])
		cell.add_theme_color_override("font_color", Color.WHITE)


func _clear_compare() -> void:
	for key in compare_cells.keys():
		for cell in compare_cells[key]:
			(cell as Label).text = "—"
			(cell as Label).add_theme_color_override("font_color", Color.WHITE)
	if lbl_compare_note != null:
		lbl_compare_note.text = (
			"Press Compare all to put every strategy on this seed. "
			+ "Lower wait is better. Higher throughput is better."
		)


func _highlight_compare(snaps: Array) -> void:
	var lower_better := ["wait", "done", "long", "queue", "left", "straight", "right", "swaps"]
	var higher_better := ["flow", "cars", "green"]
	for key in lower_better + higher_better:
		if not compare_cells.has(key):
			continue
		var best := 0
		var best_val := float(_compare_raw(snaps[0])[key])
		for i in range(1, 3):
			var v := float(_compare_raw(snaps[i])[key])
			if key in lower_better:
				if v < best_val:
					best = i
					best_val = v
			else:
				if v > best_val:
					best = i
					best_val = v
		for i in range(3):
			var cell: Label = (compare_cells[key] as Array)[i]
			var same := absf(float(_compare_raw(snaps[i])[key]) - best_val) < 0.0001
			cell.add_theme_color_override("font_color", COL_GOOD if same else Color.WHITE)


func _run_paired_compare() -> void:
	if sim == null:
		return
	var seed_now: int = int(sim.seed)
	var snaps: Array = []
	for i in range(STRATEGIES.size()):
		var trial = TrafficSimScript.new(
			STRATEGIES[i], SCENARIOS[scenario_i], seed_now, BEHAVIOURS[behaviour_i]
		)
		trial.set_custom(fleet, min_green_s, custom_rates)
		for t in range(COMPARE_TICKS):
			trial.step()
		var snap: Dictionary = trial.snapshot()
		snaps.append(snap)
		_fill_compare_column(i, snap)
	_highlight_compare(snaps)
	compare_frozen = true
	lbl_compare_note.text = (
		"%s  ·  %s  ·  seed %d  ·  %d simulated seconds  ·  best wait/throughput in green"
		% [SCENARIOS[scenario_i], _behaviour_label(BEHAVIOURS[behaviour_i]), seed_now, COMPARE_TICKS]
	)


# ---------------------------------------------------------------------------
# Your junction: the three questions and the verdict
# ---------------------------------------------------------------------------

## Width of wrapped text in a card. Narrow enough to leave most of the screen to the
## junction, wide enough for the longest answer to fit on one line.
const CARD_TEXT_WIDTH := 340

## Asks about a junction in everyday words, beside the junction rather than over it.
## Each answer sets an option the controls bar already has, straight away, so the
## traffic on screen is the junction being described and the verdict comes from the
## same model as everything else.
func _build_junction_card(parent: Node) -> void:
	var box := _card(parent)
	box.add_theme_constant_override("separation", 6)
	junction_card = box.get_parent() as Control
	var title := _label(box, "YOUR JUNCTION", 13, COL_ACCENT)
	_explain(title, "A junction you know. Pick what it is like and the junction on screen changes to match. The model can then try all three signal methods on it.")
	lbl_junction_now = _wrapped(box, "", 13, Color.WHITE)
	_explain(lbl_junction_now, "The signal method the junction on screen is using, and its traffic as a share of what one road can clear.")

	var ask := VBoxContainer.new()
	ask.add_theme_constant_override("separation", 6)
	box.add_child(ask)
	junction_questions = ask
	_wrapped(ask, "What is a junction you know like? The junction on screen changes as you pick each answer.", 13, COL_DIM)
	start_traffic_buttons = _option_buttons(
		ask, "How busy is the busiest road at the time you care about?", START_TRAFFIC, _choose_scenario
	)
	start_driver_buttons = _option_buttons(ask, "What do drivers do at a red light?", START_DRIVERS, _choose_behaviour)
	var fleet_answers: Array = []
	for item in FLEET_PRESETS:
		fleet_answers.append(item[1])
	start_fleet_buttons = _option_buttons(ask, "How many trucks and buses are there?", fleet_answers, _answer_fleet)
	_build_counts_input(ask)
	_primary(_dialog_button(ask, "Which signal works best here?", _start_verdict))
	_wrapped(ask, "This is a simplified model of a generic junction. It is not advice for real traffic control.", 12, COL_DIM)

	var answer := VBoxContainer.new()
	answer.add_theme_constant_override("separation", 6)
	answer.visible = false
	box.add_child(answer)
	junction_answer = answer
	lbl_result_setup = _wrapped(answer, "", 13, COL_DIM)
	_label(answer, "WHICH SIGNAL WORKS BEST HERE?", 13, COL_ACCENT)
	lbl_result_verdict = _wrapped(answer, "", 15, Color.WHITE)
	var grid := GridContainer.new()
	grid.columns = 5
	grid.add_theme_constant_override("h_separation", 10)
	grid.add_theme_constant_override("v_separation", 2)
	answer.add_child(grid)
	_label(grid, "", 12, COL_DIM)
	for head in [
		["Wait", "Average wait, in seconds, including cars still queuing at the end."],
		["Cars/h", "Cars through the junction in an hour."],
		["Lost/h", "Time lost per hour: the waiting of every car added together."],
	]:
		var h := _label(grid, String(head[0]), 12, COL_ACCENT)
		h.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		h.custom_minimum_size.x = 50
		_explain(h, String(head[1]))
	_label(grid, "", 12, COL_DIM)
	result_cells.clear()
	watch_buttons.clear()
	for i in range(STRATEGIES.size()):
		var name_label := _label(grid, String(COMPARE_NAMES[i]), 14, Color.WHITE)
		name_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		var cells: Array = [name_label]
		for k in range(3):
			var cell := _label(grid, "—", 14, Color.WHITE)
			cell.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
			cell.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
			cells.append(cell)
		result_cells.append(cells)
		var watch := Button.new()
		watch.text = "Watch"
		watch.add_theme_font_size_override("font_size", 13)
		watch.pressed.connect(_choose_strategy.bind(i))
		_explain(watch, "Put this signal method on the junction.")
		grid.add_child(watch)
		watch_buttons.append(watch)
	_wrapped(answer, (
		"Each method ran on the same %d traffic patterns of %d simulated minutes. "
		% [VERDICT_SEEDS, int(VERDICT_TICKS / 60.0)]
		+ "Average wait includes cars still queuing at the end. Time lost per hour is the "
		+ "waiting of every car added together, so 10 h means the cars lost 10 hours "
		+ "between them in one hour. This is a simplified model of a generic junction, "
		+ "not advice for real traffic control."
	), 12, COL_DIM)
	lbl_result_saved = _wrapped(answer, "", 12, COL_GOOD)
	var rrow := HBoxContainer.new()
	rrow.add_theme_constant_override("separation", 8)
	answer.add_child(rrow)
	save_button = _dialog_button(rrow, "Save picture", _save_picture)
	_spacer(rrow, true)
	_dialog_button(rrow, "Change answers", _show_questions)
	_keep_panel("junction", junction_card, true)


## Lets someone type in real counts from a road they know instead of picking one of
## the four traffic levels. Count the cars arriving on each road for 5 minutes and
## divide by 5 to get cars a minute.
func _build_counts_input(parent: Node) -> void:
	var cap := _wrapped(parent, "Or use real counts: cars arriving each minute on each road", 13, COL_ACCENT)
	_explain(cap, "Stand at the junction, count the cars that arrive on each road for 5 minutes, and divide by 5. One road can clear about 22 cars a minute.")
	var grid := GridContainer.new()
	grid.columns = 4
	grid.add_theme_constant_override("h_separation", 6)
	grid.add_theme_constant_override("v_separation", 4)
	parent.add_child(grid)
	for item in [["N", "North"], ["E", "East"], ["S", "South"], ["W", "West"]]:
		_label(grid, String(item[1]), 13, Color.WHITE)
		var spin := SpinBox.new()
		spin.min_value = 0
		spin.max_value = 50
		spin.step = 1
		spin.value = roundi(float(custom_rates[item[0]]) * 60.0)
		spin.custom_minimum_size.x = 70
		_explain(spin, "Cars a minute arriving on this road.")
		grid.add_child(spin)
		road_spins[item[0]] = spin
	_dialog_button(parent, "Use my counts", _use_counts)


func _use_counts() -> void:
	for a in APPROACHES:
		var per_min := float((road_spins[a] as SpinBox).value)
		# The model allows at most one arrival a second per road
		custom_rates[a] = minf(per_min / 60.0, 0.95)
	scenario_i = SCENARIOS.find("Your road")
	compare_frozen = false
	_clear_compare()
	_reset_sim()
	_sync_buttons()


# ---------------------------------------------------------------------------
# Race: the three methods side by side on the same traffic, live
# ---------------------------------------------------------------------------

func _build_race_card(parent: Node) -> void:
	var card := _card(parent)
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 10)
	card.add_child(head)
	var title := _label(head, "RACE", 13, COL_ACCENT)
	_explain(title, "All three signal methods run at the same time on exactly the same cars. The bars show how many cars are waiting right now. Shorter is better.")
	var go := Button.new()
	go.text = "Start race"
	go.add_theme_font_size_override("font_size", 14)
	_explain(go, "Races the three methods for 10 simulated minutes on this traffic level, driver mode and seed.")
	go.pressed.connect(_start_race)
	head.add_child(go)
	lbl_race_clock = _label(head, "", 13, COL_DIM)
	race_bars.clear()
	race_waits.clear()
	race_names.clear()
	for i in range(STRATEGIES.size()):
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 8)
		card.add_child(row)
		var name_label := _label(row, String(STRATEGY_NAMES[i]), 13, Color.WHITE)
		name_label.custom_minimum_size.x = 120
		race_names.append(name_label)
		var holder := Control.new()
		holder.custom_minimum_size = Vector2(RACE_BAR_WIDTH, 16)
		row.add_child(holder)
		var back := ColorRect.new()
		back.color = Color(1, 1, 1, 0.08)
		back.size = Vector2(RACE_BAR_WIDTH, 16)
		holder.add_child(back)
		var bar := ColorRect.new()
		bar.color = COL_GOOD
		bar.size = Vector2(0, 16)
		holder.add_child(bar)
		race_bars.append(bar)
		var wait := _label(row, "—", 13, Color.WHITE)
		wait.custom_minimum_size.x = 70
		wait.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		race_waits.append(wait)
	lbl_race_note = _wrapped(card, "Press Start race. Bar = cars waiting now. Number = average wait so far.", 12, COL_DIM)
	_keep_panel("race", card.get_parent() as Control, false)


func _start_race() -> void:
	race_sims.clear()
	var seed_now: int = int(sim.seed) if sim != null else 1
	for i in range(STRATEGIES.size()):
		var r = TrafficSimScript.new(
			STRATEGIES[i], SCENARIOS[scenario_i], seed_now, BEHAVIOURS[behaviour_i]
		)
		r.set_custom(fleet, min_green_s, custom_rates)
		race_sims.append(r)
	race_accum = 0.0
	lbl_race_note.text = "%s traffic  ·  %s drivers  ·  same cars for all three" % [
		SCENARIOS[scenario_i], _behaviour_label(BEHAVIOURS[behaviour_i])
	]
	_update_race()


func _advance_race(delta: float) -> void:
	if race_sims.is_empty() or int(race_sims[0].tick) >= RACE_TICKS:
		return
	race_accum += delta * RACE_TICKS_PER_SEC
	while race_accum >= 1.0 and int(race_sims[0].tick) < RACE_TICKS:
		race_accum -= 1.0
		for r in race_sims:
			r.step()
	_update_race()


func _update_race() -> void:
	if race_sims.is_empty():
		return
	var waits: Array = []
	for r in race_sims:
		waits.append(float(r.live_wait_s()))
	var best := 0
	for i in range(waits.size()):
		if waits[i] < waits[best]:
			best = i
	for i in range(race_sims.size()):
		var total := 0
		for q in (race_sims[i].queue_lengths() as Dictionary).values():
			total += int(q)
		var frac := clampf(float(total) / RACE_QUEUE_FULL, 0.0, 1.0)
		var bar: ColorRect = race_bars[i]
		bar.size = Vector2(RACE_BAR_WIDTH * frac, 16)
		bar.color = _queue_colour(int(total / 4.0))
		var lead: bool = i == best and int(race_sims[0].tick) > 30
		(race_waits[i] as Label).text = "%.1f s" % waits[i]
		(race_waits[i] as Label).add_theme_color_override("font_color", COL_GOOD if lead else Color.WHITE)
		(race_names[i] as Label).add_theme_color_override("font_color", COL_GOOD if lead else Color.WHITE)
	var t := int(race_sims[0].tick)
	lbl_race_clock.text = "%d:%02d / %d:00" % [int(t / 60.0), t % 60, int(RACE_TICKS / 60.0)]
	if t >= RACE_TICKS:
		lbl_race_note.text = "Finished. %s had the shortest average wait on these cars." % STRATEGY_NAMES[best]


func _wrapped(parent: Node, text: String, size: int, colour: Color) -> Label:
	var l := _label(parent, text, size, colour)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.custom_minimum_size.x = CARD_TEXT_WIDTH
	return l


func _dialog_button(parent: Node, text: String, handler: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.add_theme_font_size_override("font_size", 15)
	b.custom_minimum_size.y = 36
	b.pressed.connect(handler)
	parent.add_child(b)
	return b


## One question, with its answers as buttons where exactly one is held down. Picking
## an answer calls handler with its index.
func _option_buttons(parent: Node, question: String, answers: Array, handler: Callable) -> Array:
	_wrapped(parent, question, 14, Color.WHITE)
	var holder := VBoxContainer.new()
	holder.add_theme_constant_override("separation", 3)
	parent.add_child(holder)
	var group := ButtonGroup.new()
	var made: Array = []
	var held_style: StyleBox = null
	for i in range(answers.size()):
		var b := Button.new()
		b.text = String(answers[i])
		b.toggle_mode = true
		b.button_group = group
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.custom_minimum_size.y = 30
		b.add_theme_font_size_override("font_size", 13)
		b.pressed.connect(handler.bind(i))
		holder.add_child(b)
		if held_style == null:
			held_style = _held_style(b)
		b.add_theme_stylebox_override("pressed", held_style)
		b.add_theme_stylebox_override("hover_pressed", held_style)
		b.add_theme_color_override("font_pressed_color", Color.WHITE)
		b.add_theme_color_override("font_hover_pressed_color", Color.WHITE)
		made.append(b)
	return made


## Same padding as a normal button, so the text does not jump when an answer is picked
func _held_style(b: Button) -> StyleBox:
	var style := StyleBoxFlat.new()
	style.bg_color = Color(0.13, 0.32, 0.50, 0.95)
	style.border_color = COL_ACCENT
	style.set_border_width_all(1)
	style.set_corner_radius_all(3)
	var base := b.get_theme_stylebox("normal")
	for side in [SIDE_LEFT, SIDE_TOP, SIDE_RIGHT, SIDE_BOTTOM]:
		style.set_content_margin(side, base.get_margin(side))
	return style


## The button that answers the question stands out from the answers above it
func _primary(b: Button) -> void:
	var style := _held_style(b) as StyleBoxFlat
	var hover := style.duplicate() as StyleBoxFlat
	hover.bg_color = Color(0.18, 0.42, 0.64, 0.95)
	b.add_theme_stylebox_override("normal", style)
	b.add_theme_stylebox_override("hover", hover)
	b.add_theme_stylebox_override("pressed", hover)
	b.add_theme_color_override("font_color", Color.WHITE)
	b.add_theme_color_override("font_hover_color", Color.WHITE)
	b.add_theme_color_override("font_pressed_color", Color.WHITE)


func _hold_one(buttons: Array, held: int) -> void:
	for i in range(buttons.size()):
		(buttons[i] as Button).set_pressed_no_signal(i == held)


## -1 when the mix was set by hand and matches none of the presets
func _fleet_preset_index() -> int:
	for i in range(FLEET_PRESETS.size()):
		var mix: Dictionary = FLEET_PRESETS[i][2]
		var same := true
		for kind in mix.keys():
			if absf(float(fleet.get(kind, 0.0)) - float(mix[kind])) > 0.001:
				same = false
		if same:
			return i
	return -1


func _answer_fleet(i: int) -> void:
	_set_fleet(FLEET_PRESETS[i][2])


## Back to the questions. Anything that changes the junction comes here too, because
## an answer still on screen would be about a different junction.
func _show_questions() -> void:
	verdict_jobs.clear()
	verdict_best = -1
	if junction_answer != null:
		junction_answer.visible = false
		junction_questions.visible = true
	_sync_buttons()


## Works out the answer for the junction already on screen, a few runs per frame, while
## the junction keeps running beside it
func _start_verdict() -> void:
	if tip_owner != null:
		_hide_tip(tip_owner)
	verdict_setup = {
		"scenario": SCENARIOS[scenario_i],
		"behaviour": BEHAVIOURS[behaviour_i],
		"fleet": fleet.duplicate(),
		"min_green": min_green_s,
		"rates": custom_rates.duplicate(),
	}
	verdict_runs.clear()
	for i in range(STRATEGIES.size()):
		verdict_runs.append([])
	verdict_jobs.clear()
	for s in range(1, VERDICT_SEEDS + 1):
		for i in range(STRATEGIES.size()):
			verdict_jobs.append([i, s])
	verdict_total = verdict_jobs.size()
	verdict_best = -1

	var fleet_i := _fleet_preset_index()
	var mix_text := "your own vehicle mix"
	if fleet_i >= 0:
		mix_text = String(FLEET_PRESETS[fleet_i][1]).to_lower()
	var setup := "%s traffic  ·  %s drivers  ·  %s" % [
		SCENARIOS[scenario_i], _behaviour_label(BEHAVIOURS[behaviour_i]), mix_text
	]
	if min_green_s != TrafficSimScript.MIN_GREEN:
		setup += "  ·  minimum green %d s" % min_green_s
	lbl_result_setup.text = setup
	lbl_result_verdict.text = "Working it out…"
	lbl_result_saved.text = ""
	for cells in result_cells:
		for k in range(1, 4):
			(cells[k] as Label).text = "—"
		for cell in cells:
			(cell as Label).add_theme_color_override("font_color", Color.WHITE)
	save_button.disabled = true
	junction_questions.visible = false
	junction_answer.visible = true
	_sync_buttons()


## A few runs per frame, so the window keeps drawing while the verdict is worked out
func _advance_verdict() -> void:
	var began := Time.get_ticks_msec()
	while not verdict_jobs.is_empty() and Time.get_ticks_msec() - began < 12:
		var job: Array = verdict_jobs.pop_front()
		var trial = TrafficSimScript.new(
			STRATEGIES[job[0]], verdict_setup["scenario"], int(job[1]), verdict_setup["behaviour"]
		)
		trial.set_custom(verdict_setup["fleet"], int(verdict_setup["min_green"]), verdict_setup["rates"])
		for t in range(VERDICT_TICKS):
			trial.step()
		(verdict_runs[job[0]] as Array).append(_verdict_measures(trial))
	if verdict_jobs.is_empty():
		_finish_verdict()
	else:
		lbl_result_verdict.text = "Working it out…  %d of %d runs" % [
			verdict_total - verdict_jobs.size(), verdict_total
		]


func _verdict_measures(trial) -> Dictionary:
	var snap: Dictionary = trial.snapshot()
	var samples: Array = trial.queue_samples
	var third := int(samples.size() / 3.0)
	return {
		"wait": float(snap["live_waiting_time_s"]),
		"flow": float(snap["throughput_vehicles_per_hour"]),
		# Little's law: the average number of cars waiting is the car-hours lost per hour
		"lost": float(snap["mean_queue"]) * APPROACHES.size(),
		"swaps": float(snap["phase_changes"]),
		"early_queue": _mean_of(samples.slice(third, 2 * third)),
		"late_queue": _mean_of(samples.slice(2 * third)),
	}


func _mean_of(values: Array) -> float:
	if values.is_empty():
		return 0.0
	var total := 0.0
	for v in values:
		total += float(v)
	return total / float(values.size())


func _finish_verdict() -> void:
	var means: Array = []
	for runs in verdict_runs:
		var m := {}
		for key in (runs[0] as Dictionary).keys():
			var values: Array = []
			for r in runs:
				values.append(r[key])
			m[key] = _mean_of(values)
		means.append(m)
	var order := range(means.size())
	order.sort_custom(func(a, b): return float(means[a]["wait"]) < float(means[b]["wait"]))
	verdict_best = int(order[0])
	for i in range(means.size()):
		var cells: Array = result_cells[i]
		(cells[1] as Label).text = "%.1f s" % float(means[i]["wait"])
		(cells[2] as Label).text = "%d" % roundi(float(means[i]["flow"]))
		(cells[3] as Label).text = "%.1f h" % float(means[i]["lost"])
		for cell in cells:
			(cell as Label).add_theme_color_override("font_color", COL_GOOD if i == verdict_best else Color.WHITE)
	lbl_result_verdict.text = _verdict_text(means, order)
	save_button.disabled = false
	# The junction then runs the best method, so the answer is what is on screen
	if verdict_best != strategy_i:
		_choose_strategy(verdict_best)
	else:
		_sync_buttons()


## More cars arrive than the junction can clear when the queue is still growing at the
## end of the run even with the best method. Trucks and buses take longer to clear, so
## a mix can do this when the car count alone would fit.
func _over_capacity(means: Array, best: int) -> bool:
	var busiest := 0.0
	var setup_rates: Dictionary = verdict_setup["rates"]
	if verdict_setup["scenario"] != "Your road":
		setup_rates = TrafficSimScript.ARRIVAL_RATES[verdict_setup["scenario"]]
	for rate in setup_rates.values():
		busiest = maxf(busiest, float(rate))
	if busiest > APPROACH_CAPACITY:
		return true
	return _queue_grows(means[best])


func _queue_grows(m: Dictionary) -> bool:
	return float(m["late_queue"]) > GROWING_QUEUE * maxf(float(m["early_queue"]), 1.0)


## A longer average wait alone hides that a queue never clears
func _growing_note(means: Array, best: int) -> String:
	var growing: Array = []
	for i in range(means.size()):
		if i != best and _queue_grows(means[i]):
			growing.append(String(STRATEGY_NAMES[i]).to_lower())
	if growing.is_empty():
		return ""
	return " With %s the queue does not clear and keeps growing." % " and ".join(growing)


func _verdict_text(means: Array, order: Array) -> String:
	var best := int(order[0])
	var second := int(order[1])
	var worst := int(order[2])
	var w_best := float(means[best]["wait"])
	var w_second := float(means[second]["wait"])
	var w_worst := float(means[worst]["wait"])
	if _over_capacity(means, best):
		var jammed := (
			"More cars arrive than this junction can clear, so the queues keep growing "
			+ "whichever signal is used. Signal timing cannot fix that; the junction needs "
			+ "fewer cars or more road space. "
		)
		if w_second - w_best <= 0.05 * w_best:
			jammed += "%s and %s do about the same (%.0f s and %.0f s average wait)." % [
				STRATEGY_NAMES[best], String(STRATEGY_NAMES[second]).to_lower(), w_best, w_second
			]
		else:
			jammed += "%s does the least badly, with an average wait of %.0f s." % [STRATEGY_NAMES[best], w_best]
		var swaps_worst := float(means[worst]["swaps"])
		if w_worst > 1.10 * w_best and swaps_worst > 1.2 * float(means[best]["swaps"]):
			jammed += (
				" %s does worst. It changed the lights about %d times in %d minutes, and each "
				% [STRATEGY_NAMES[worst], roundi(swaps_worst), int(VERDICT_TICKS / 60.0)]
				+ "change gives %d seconds of amber and all-red when no road has a green."
				% (TrafficSimScript.YELLOW + TrafficSimScript.ALL_RED)
			)
		return jammed
	var w_fixed := float(means[0]["wait"])
	if best == 0:
		return (
			"Fixed-time works best here. The adaptive signals do not cut the wait at this "
			+ "traffic level: %.1f s with fixed-time, %.1f s with %s and %.1f s with %s."
			% [
				w_fixed, w_second, String(STRATEGY_NAMES[second]).to_lower(),
				w_worst, String(STRATEGY_NAMES[worst]).to_lower(),
			]
			+ _growing_note(means, best)
			+ " Why? When every road is busy, the smart signals keep switching green to "
			+ "whichever queue looks longest, and every switch costs %d seconds of amber "
			% (TrafficSimScript.YELLOW + TrafficSimScript.ALL_RED)
			+ "and red when no car moves. A steady timer wastes less of that time."
		)
	var cut := (w_fixed - w_best) / w_fixed * 100.0
	if cut < 5.0:
		return (
			"Fixed-time is about as good as the adaptive signals here: %.1f s average wait "
			% w_fixed
			+ "against %.1f s with %s. Changing the signal method would make little difference."
			% [w_best, String(STRATEGY_NAMES[best]).to_lower()]
			+ _growing_note(means, best)
		)
	var text := "%s works best here. Cars wait %.1f s on average instead of %.1f s with fixed-time, %.0f%% less." % [
		STRATEGY_NAMES[best], w_best, w_fixed, cut
	]
	var saved := float(means[0]["lost"]) - float(means[best]["lost"])
	if saved >= 0.1:
		text += " Across the junction that saves about %.1f hours of waiting every hour." % saved
	if second != 0 and w_second - w_best <= 0.05 * w_best:
		text += " %s is almost as good." % STRATEGY_NAMES[second]
	return text + _growing_note(means, best)


## Saves the screen with the result on it, so it can be shown to someone else
func _save_picture() -> void:
	lbl_result_saved.text = ""
	await RenderingServer.frame_post_draw
	var image := get_viewport().get_texture().get_image()
	var folder := OS.get_system_dir(OS.SYSTEM_DIR_PICTURES)
	if folder == "" or not DirAccess.dir_exists_absolute(folder):
		folder = OS.get_user_data_dir()
	var stamp := Time.get_datetime_string_from_system().replace("T", " ").replace(":", "-")
	var path := folder.path_join("Traffic junction result %s.png" % stamp)
	if image.save_png(path) == OK:
		lbl_result_saved.text = "Saved to " + path
	else:
		lbl_result_saved.text = "Could not save the picture in " + folder


func _mix_tip(kind: String) -> String:
	match kind:
		"car":
			return "The default vehicle. Free lefts and rare long-wait jumps follow the Drivers setting."
		"truck":
			return "Bigger and slower than a car. Turns wide. Always waits for green."
		"bus":
			return "Longest vehicle. Turns slow and wide. Always waits for green, so a bus at the front holds the queue."
		_:
			return ""


func _nudge_mix(kind: String, step: float) -> void:
	var old_k := float(fleet.get(kind, 0.0))
	var new_k := clampf(old_k + step, 0.0, 1.0)
	var old_rest := 1.0 - old_k
	var new_rest := 1.0 - new_k
	if old_rest < 0.001:
		if step < 0.0:
			var share := -step / float(VEHICLE_KINDS.size() - 1)
			for k in VEHICLE_KINDS:
				if k == kind:
					fleet[k] = new_k
				else:
					fleet[k] = share
		_reset_sim()
		_show_questions()
		return
	for k in VEHICLE_KINDS:
		if k == kind:
			fleet[k] = new_k
		else:
			fleet[k] = float(fleet.get(k, 0.0)) * new_rest / old_rest
	_reset_sim()
	_show_questions()


func _set_fleet(mix: Dictionary) -> void:
	fleet = mix.duplicate()
	_reset_sim()
	_show_questions()


func _nudge_min_green(step: int) -> void:
	min_green_s = clampi(min_green_s + step, 6, 30)
	if sim != null:
		sim.min_green = min_green_s
	_show_questions()


## Selecting a setting always restarts the run, so every comparison starts fresh.
## The signal method is not part of the junction, so the answer stays on screen.
func _choose_strategy(i: int) -> void:
	strategy_i = i
	_reset_sim()
	_sync_buttons()


func _choose_scenario(i: int) -> void:
	scenario_i = i
	compare_frozen = false
	_clear_compare()
	_reset_sim()
	_show_questions()


func _choose_behaviour(i: int) -> void:
	behaviour_i = i
	compare_frozen = false
	_clear_compare()
	_reset_sim()
	_show_questions()


## Keep the buttons showing the truth when the setting was changed by the keyboard,
## or by a tool driving the scene, rather than by clicking
func _sync_buttons() -> void:
	if strategy_buttons.is_empty():
		return  # HUD not built yet
	for i in range(strategy_buttons.size()):
		(strategy_buttons[i] as Button).set_pressed_no_signal(i == strategy_i)
	for i in range(scenario_buttons.size()):
		(scenario_buttons[i] as Button).set_pressed_no_signal(i == scenario_i)
	for i in range(behaviour_buttons.size()):
		(behaviour_buttons[i] as Button).set_pressed_no_signal(i == behaviour_i)
	if pause_button != null:
		pause_button.text = "Resume" if paused else "Pause"
	for kind in mix_value_labels.keys():
		var lab: Label = mix_value_labels[kind]
		lab.text = "%d%%" % int(round(float(fleet.get(kind, 0.0)) * 100.0))
	if lbl_min_green != null:
		lbl_min_green.text = "%d s" % min_green_s
	_hold_one(start_traffic_buttons, scenario_i)
	_hold_one(start_driver_buttons, behaviour_i)
	_hold_one(start_fleet_buttons, _fleet_preset_index())
	for i in range(watch_buttons.size()):
		var wb: Button = watch_buttons[i]
		wb.text = "Watching" if i == strategy_i else "Watch"
		wb.disabled = verdict_best < 0 or i == strategy_i


func _update_camera() -> void:
	pitch = clampf(pitch, 15.0, 80.0)
	distance = clampf(distance, 14.0, 80.0)
	var rad_yaw := deg_to_rad(yaw)
	var rad_pitch := deg_to_rad(pitch)
	cam.position = Vector3(
		distance * sin(rad_yaw) * cos(rad_pitch),
		distance * sin(rad_pitch),
		distance * cos(rad_yaw) * cos(rad_pitch)
	)
	cam.look_at(Vector3.ZERO, Vector3.UP)
	_frame_junction()


## Puts the middle of the junction in the middle of the space the cards leave free,
## not the middle of the window, where the cards would cover part of it. The camera
## still orbits the junction; the picture is only shifted.
func _frame_junction() -> void:
	if cam == null or hud_strip == null:
		return
	var view := get_viewport().get_visible_rect().size
	var left := 0.0
	var right := view.x
	var top := hud_strip.get_global_rect().end.y
	var bottom := view.y
	if hud_left.visible:
		left = (hud_left.get_parent() as Control).get_global_rect().end.x
	if hud_right.visible:
		right = (hud_right.get_parent() as Control).get_global_rect().position.x
	var bar: Control = hud_panels.get("controls")
	if bar != null and bar.visible:
		bottom = bar.get_global_rect().position.y
	if right - left < 1.0 or bottom - top < 1.0:
		return
	var want := Vector2((left + right) * 0.5, (top + bottom) * 0.5)
	var focal := view.y * 0.5 / tan(deg_to_rad(cam.fov) * 0.5)
	cam.h_offset = (view.x * 0.5 - want.x) * distance / focal
	cam.v_offset = (want.y - view.y * 0.5) * distance / focal


func _input(event: InputEvent) -> void:
	# Camera has to live here, not in _unhandled_input. The HUD is a full-screen
	# overlay; anything it marks as handled never reaches unhandled, which is
	# exactly how orbit and zoom went dead.
	if event is InputEventMouseButton:
		var mb := event as InputEventMouseButton
		if mb.button_index == MOUSE_BUTTON_RIGHT:
			dragging = mb.pressed
		elif mb.pressed and mb.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			# Not over a card, so the view does not zoom while someone reads one
			if get_viewport().gui_get_hovered_control() != null:
				return
			distance += -2.5 if mb.button_index == MOUSE_BUTTON_WHEEL_UP else 2.5
			_update_camera()
	elif event is InputEventMouseMotion and dragging:
		var mm := event as InputEventMouseMotion
		yaw -= mm.relative.x * 0.4
		pitch += mm.relative.y * 0.35
		_update_camera()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_1:
				_choose_strategy(0)
			KEY_2:
				_choose_strategy(1)
			KEY_3:
				_choose_strategy(2)
			KEY_N:
				_choose_scenario(0)
			KEY_P:
				_choose_scenario(1)
			KEY_U:
				_choose_scenario(2)
			KEY_C:
				_choose_scenario(3)
			KEY_B:
				_choose_behaviour((behaviour_i + 1) % BEHAVIOURS.size())
			KEY_SPACE:
				paused = not paused
				_sync_buttons()
			KEY_R:
				compare_frozen = false
				_clear_compare()
				_reset_sim()


func _process(delta: float) -> void:
	if sim == null:
		return
	if not verdict_jobs.is_empty():
		_advance_verdict()
	_advance_race(delta)
	if not paused:
		accum += delta
		while accum >= SEC_PER_SIM_TICK:
			accum -= SEC_PER_SIM_TICK
			sim.step()
			_ingest_sim_events()
			# Sampled per simulated second, not per frame, so the graph means the
			# same thing whatever frame rate the machine happens to manage
			_sample_metrics()
		_update_lanes(delta, false)
		_release_holds(delta)
		_move_visuals(delta)
	_update_lights()
	_update_hud()
	# Every frame, because a card changes size when its answer or text changes
	_frame_junction()


# ---------------------------------------------------------------------------
# Sim events -> visuals
# ---------------------------------------------------------------------------

func _new_visual(id: int, approach: String, movement: String, back: float, kind: String = "car") -> void:
	var node := _make_car_mesh(movement, kind)
	cars_root.add_child(node)
	node.position = _lane_point(approach, back)
	node.rotation_degrees = Vector3(0, _lane_yaw(approach), 0)
	visuals[id] = {
		"node": node,
		"approach": approach,
		"movement": movement,
		"kind": kind,
		"half_len": float(KIND_HALF_LEN.get(kind, CAR_HALF_LEN)),
		"half_wid": float(KIND_HALF_WID.get(kind, CAR_HALF_WID)),
		"key": _key(approach, movement),
		"state": "queue",
		"hold_t": 0.0,
		"poly": [],
		"cum": [],
		"total": 0.0,
		"s": 0.0,
		"s_stop": 0.0,
		"entered_box": false,
		"cleared_box": false,
		"on_red": false,
		"stuck_t": 0.0,
	}


## Furthest-back car on this approach, so a new arrival can be placed behind it
## instead of inside it. Released cars count too: the model can let a car go while
## its picture is still a long way back up the road.
func _lane_tail_back(approach: String) -> float:
	var tail := -1.0e9
	for id in visuals.keys():
		var v: Dictionary = visuals[id]
		if String(v["approach"]) != approach:
			continue
		if v["state"] == "cross":
			tail = maxf(tail, -_along(v))
		else:
			tail = maxf(tail, _back_of(approach, (v["node"] as Node3D).position))
	return tail


## Put a car at the back of the queue, unless the queue has already run off the end
## of the road. Returns false if it was left undrawn.
func _spawn_visual(id: int, approach: String, movement: String, kind: String = "car") -> bool:
	var dummy := {"half_len": float(KIND_HALF_LEN.get(kind, CAR_HALF_LEN))}
	var gap := CAR_HALF_LEN + float(dummy["half_len"]) + 0.6
	var back := maxf(SPAWN_BACK, _lane_tail_back(approach) + gap)
	if back > MAX_VISIBLE_BACK:
		return false
	_new_visual(id, approach, movement, back, kind)
	return true


func _ingest_sim_events() -> void:
	for s in sim.just_spawned:
		var id := int(s["id"])
		if visuals.has(id):
			continue
		_spawn_visual(id, String(s["approach"]), String(s["movement"]), String(s.get("kind", "car")))

	for e in sim.just_exited:
		var id := int(e["id"])
		var approach := String(e["approach"])
		var movement := String(e["movement"])
		if not visuals.has(id):
			_new_visual(id, approach, movement, 0.0, String(e.get("kind", "car")))
		var v: Dictionary = visuals[id]
		v["state"] = "hold"
		v["hold_t"] = 0.0
		v["on_red"] = bool(e.get("on_red", false))
		var queue: Array = holds[approach]
		if not queue.has(id):
			queue.append(id)


## Cars on each approach, ordered from the stop line backwards. Cars waiting for a
## safe gap come first, because they are still sitting at the front of the lane.
func _lane_orders() -> Dictionary:
	var out := {}
	for a in APPROACHES:
		out[a] = (holds[a] as Array).duplicate()
	var queued := {}
	for a in APPROACHES:
		queued[a] = []
	for a in APPROACHES:
		undrawn[a] = 0
	for vinfo in sim.queued_vehicles():
		var id := int(vinfo["id"])
		var approach := String(vinfo["approach"])
		if not visuals.has(id):
			if not _spawn_visual(id, approach, String(vinfo["movement"]), String(vinfo.get("kind", "car"))):
				# Queue is longer than the road; counted but not drawn
				undrawn[approach] = int(undrawn[approach]) + 1
				continue
		(queued[approach] as Array).append([int(vinfo["index"]), id])
	for a in APPROACHES:
		var rows: Array = queued[a]
		rows.sort_custom(func(x, y): return x[0] < y[0])
		for row in rows:
			(out[a] as Array).append(row[1])
	return out


## Car-following along each approach: nobody closes to less than MIN_GAP on the car
## in front, and nobody reverses. This is what stops the tail of a queue stacking up.
func _update_lanes(delta: float, snap: bool) -> void:
	var orders := _lane_orders()
	for approach in APPROACHES:
		var order: Array = orders[approach]
		if order.is_empty():
			continue
		# Cars already past the stop line hold the queue back. A car still rolling
		# up to the line is not ahead yet, so it must not pin the next car 20 m back.
		# Crossing vehicles occupy the road they are still on, so the next
		# vehicle cannot pack through them.
		var front_block := 0.0
		var first_id: int = -1
		if not order.is_empty():
			first_id = int(order[0])
		for id in visuals.keys():
			var v: Dictionary = visuals[id]
			if v["state"] != "cross" or String(v["approach"]) != approach:
				continue
			var extra := MIN_GAP
			if first_id >= 0 and visuals.has(first_id):
				extra = _centre_gap(v, visuals[first_id])
			if _along(v) < 0.0:
				var occupy := _back_of(approach, (v["node"] as Node3D).position)
				front_block = maxf(front_block, occupy + extra)
			else:
				front_block = maxf(front_block, extra - _along(v))

		var prev_back := -1.0e9
		var prev_v: Dictionary = {}
		for k in range(order.size()):
			var v: Dictionary = visuals[order[k]]
			if String(v["state"]) == "cross":
				continue
			var node: Node3D = v["node"]
			var current := _back_of(approach, node.position)
			# Hold the centre behind the stop line by half the body length, so a
			# bus's nose sits on the line instead of hanging into the box.
			var target := _line_back(v)
			if not prev_v.is_empty():
				target = maxf(target, prev_back + _centre_gap(prev_v, v))
			if k == 0:
				target = maxf(target, front_block)
			var next_back := current
			if snap:
				next_back = target
			elif target < current:
				var room := current - target
				var speed: float = clampf(room * 1.8, CREEP_SPEED, APPROACH_SPEED)
				next_back = maxf(target, current - speed * delta)
			next_back = maxf(next_back, _line_back(v))
			next_back = _lane_back_without_hit(int(order[k]), approach, current, next_back)
			node.position = _lane_point(approach, next_back)
			node.rotation_degrees = Vector3(0, _lane_yaw(approach), 0)
			prev_back = next_back
			prev_v = v


# ---------------------------------------------------------------------------
# Yielding: let a car into the junction only when it is safe
# ---------------------------------------------------------------------------

## Movements that have a claim on the junction box: cars inside it, and cars that
## have been let go but are still on their way in.
##
## Counting only the cars already inside was not enough. The model can release a car
## while its picture is still well back up the road, so two cars on crossing paths
## were both allowed to set off, met in the middle, and each stopped for the other —
## the junction gridlocked instead of anyone actually giving way.
##
## The claim is tracked as a flag rather than worked out from the car's position each
## frame. Testing the position left a gap of about half a metre between "not at the
## stop line yet" and "inside the box" where the claim vanished for a frame, and a
## conflicting car was let go in exactly that gap.
func _claimed_in_box() -> Array:
	var keys: Array = []
	for id in visuals.keys():
		var v: Dictionary = visuals[id]
		if v["state"] != "cross":
			continue
		if bool(v["cleared_box"]):
			continue
		# Crossing only starts near the stop line now, so a committed car is a
		# real claim — not a picture still 40 m up the road.
		keys.append(String(v["key"]))
	return keys


## Has the previous car from this lane moved far enough ahead to leave room?
func _lane_ahead_clear(approach: String, my_along: float) -> bool:
	for id in visuals.keys():
		var v: Dictionary = visuals[id]
		if v["state"] != "cross" or String(v["approach"]) != approach:
			continue
		var need := MIN_GAP
		# Caller is the front hold car; use a car-sized gap if we cannot see them yet.
		if _along(v) < my_along + need:
			return false
	return true


func _half_len(v: Dictionary) -> float:
	return float(v.get("half_len", CAR_HALF_LEN))


func _half_wid(v: Dictionary) -> float:
	return float(v.get("half_wid", CAR_HALF_WID))


func _centre_gap(a: Dictionary, b: Dictionary) -> float:
	return _half_len(a) + _half_len(b) + 0.6


## Metres behind the stop line so this vehicle's nose sits on the line, not in the box.
func _line_back(v: Dictionary) -> float:
	return _half_len(v)


func _head_colour(approach: String) -> String:
	if sim == null:
		return "red"
	return String(sim.colours.get(approach, "red"))


func _signal_allows_entry(v: Dictionary) -> bool:
	var colour := _head_colour(String(v["approach"]))
	if colour == "green":
		return true
	# Amber and red: only cars the model already allowed through on red.
	return bool(v.get("on_red", false))


func _free_left_allowed() -> bool:
	if sim == null:
		return false
	return bool(TrafficSimScript.FREE_LEFT_ON_RED.get(String(sim.behaviour), false))


func _release_holds(delta: float) -> void:
	for approach in APPROACHES:
		var queue: Array = holds[approach]
		if queue.is_empty():
			continue
		var id: int = queue[0]
		if not visuals.has(id):
			queue.remove_at(0)
			continue
		var v: Dictionary = visuals[id]
		var back := _back_of(approach, (v["node"] as Node3D).position)
		var colour := _head_colour(approach)
		var at_line := _line_back(v)
		# Measured from the vehicle centre. A bus's "at the line" is further back
		# than a car's, or its nose would already be in the junction.
		var limit := (at_line + 4.5) if colour == "green" else (at_line + 0.25)
		if back > limit:
			v["hold_t"] = 0.0
			continue
		if not _signal_allows_entry(v):
			v["hold_t"] = 0.0
			continue
		if not _lane_ahead_clear(approach, -back):
			continue
		# Anyone already committed to a crossing path keeps the box. The next
		# car waits at the line — including on green — so two turners do not
		# meet in the middle and freeze. An empty box still goes immediately.
		var blocked := false
		for key in _claimed_in_box():
			if _keys_conflict(String(v["key"]), key):
				blocked = true
				break
		if blocked:
			v["hold_t"] = float(v["hold_t"]) + delta
			continue
		if float(v["hold_t"]) > 0.0:
			gave_way_total += 1
		_begin_crossing(id)
		queue.remove_at(0)


func _recall_if_stopped_before_line(id: int) -> void:
	if not visuals.has(id):
		return
	var v: Dictionary = visuals[id]
	if String(v["state"]) != "cross":
		return
	if _along(v) >= 0.0:
		return
	if bool(v.get("on_red", false)):
		return
	var approach := String(v["approach"])
	if _head_colour(approach) == "green":
		return
	var node: Node3D = v["node"]
	var back := maxf(0.0, _back_of(approach, node.position))
	v["state"] = "hold"
	v["hold_t"] = 0.0
	v["poly"] = []
	v["cum"] = []
	v["total"] = 0.0
	v["s"] = 0.0
	v["s_stop"] = 0.0
	v["entered_box"] = false
	v["cleared_box"] = false
	node.position = _lane_point(approach, back)
	node.rotation_degrees = Vector3(0, _lane_yaw(approach), 0)
	var arrow := node.get_node_or_null("roof_arrow")
	if arrow != null:
		arrow.visible = true
	var queue: Array = holds[approach]
	if not queue.has(id):
		queue.append(id)
	# Several cars can be recalled on the same amber, in any order. The list has to stay
	# front to back, or the car behind treats the stop line as free and drives into
	# the one in front.
	queue.sort_custom(func(x, y): return _hold_back(approach, int(x)) < _hold_back(approach, int(y)))


func _hold_back(approach: String, id: int) -> float:
	if not visuals.has(id):
		return 0.0
	return _back_of(approach, (visuals[id]["node"] as Node3D).position)


func _begin_crossing(id: int) -> void:
	var v: Dictionary = visuals[id]
	var node: Node3D = v["node"]
	var approach := String(v["approach"])
	var movement := String(v["movement"])
	var stop: Vector3 = _stop_point(approach)
	# Drive straight up to the stop line first, then follow the canonical path,
	# so a car never starts turning from the middle of the queue. The model can
	# release a car while its picture is still well back up the road, and this is
	# what keeps that car on the tarmac instead of cutting the corner.
	var points: Array = []
	var run_up := 0.0
	if node.position.distance_to(stop) > 0.35:
		points.append(node.position)
		run_up = node.position.distance_to(stop)
	for p in _path_for(v):
		points.append(p)
	v["poly"] = points
	v["cum"] = _make_cumulative(points)
	v["total"] = float((v["cum"] as Array)[(v["cum"] as Array).size() - 1])
	v["s"] = 0.0
	# Arc length at which this car passes its own stop line, so cars from the same
	# approach can be compared even though their paths have different lengths.
	v["s_stop"] = run_up
	v["entered_box"] = false
	v["cleared_box"] = false
	v["state"] = "cross"


## Signed distance past the stop line: negative means still on the approach.
func _along(v: Dictionary) -> float:
	return float(v["s"]) - float(v["s_stop"])


# ---------------------------------------------------------------------------
# Movement
# ---------------------------------------------------------------------------

## Cars that have been released into the junction follow their path, keeping a gap
## behind anyone ahead of them on the same path, and stopping short of anyone whose
## path crosses theirs.
func _move_visuals(delta: float) -> void:
	# If the head went red/amber before this car reached the stop line, put it
	# back in the queue. Cars already over the line keep clearing the box.
	for id in visuals.keys():
		_recall_if_stopped_before_line(int(id))
	var to_free: Array = []
	for id in _crossing_order():
		var v: Dictionary = visuals[id]
		if String(v["state"]) != "cross" or (v["poly"] as Array).is_empty():
			continue
		var node: Node3D = v["node"]
		var limit := _following_limit(id, v)
		var room := limit - float(v["s"])
		# Ease off as the gap closes instead of stopping dead on the limit
		var speed: float = clampf(room * BRAKE_GAIN, CREEP_SPEED, _base_speed(v))
		var advance: float = minf(speed * delta, room)
		if advance > 0.0:
			advance = _clear_advance(id, v, advance)
		if advance > 0.0:
			v["s"] = float(v["s"]) + advance
			v["stuck_t"] = 0.0
		else:
			v["stuck_t"] = float(v.get("stuck_t", 0.0)) + delta
			advance = _unstick_crosser(id, v, delta)
			if advance > 0.0:
				v["s"] = float(v["s"]) + advance
				v["stuck_t"] = 0.0
		if String(v["state"]) != "cross" or (v["poly"] as Array).is_empty():
			continue
		var pose: Array = _pose_at(v, float(v["s"]))
		node.position = pose[0]
		node.rotation_degrees = Vector3(0, rad_to_deg(float(pose[1])), 0)
		# The arrow is for the queue: once the car has crossed its own stop line
		# it is already doing the movement, so the marker would just sit there
		# pointing the wrong way as the body rotates through the turn.
		if _along(v) >= 0.0:
			var arrow := node.get_node_or_null("roof_arrow")
			if arrow != null:
				arrow.visible = false
		# The car keeps its claim on the junction until it is out the far side
		if _in_junction(node.position):
			v["entered_box"] = true
		elif bool(v["entered_box"]):
			v["cleared_box"] = true
		if float(v["s"]) >= float(v["total"]) - 0.05:
			to_free.append(id)
	for id in to_free:
		var node2: Node = visuals[id]["node"]
		node2.queue_free()
		visuals.erase(id)


## How fast this car wants to be going right now: still rolling up to the stop line,
## easing round the turn, or back up to speed on the way out. A car that crawled all
## the way to the horizon at turning speed would block the exit road behind it.
func _base_speed(v: Dictionary) -> float:
	var scale := float(KIND_SPEED.get(String(v.get("kind", "car")), 1.0))
	if float(v["s"]) < float(v["s_stop"]):
		return APPROACH_SPEED * scale
	if _in_junction((v["node"] as Node3D).position):
		if String(v["movement"]) == "straight":
			return STRAIGHT_SPEED * scale
		var turn := float(KIND_TURN.get(String(v.get("kind", "car")), 1.0))
		return TURN_SPEED * scale * turn
	return EXIT_SPEED * scale


## Crossing cars, the ones furthest through the junction first. Fixing the order
## matters: each car has to fit around where the cars ahead of it end up, so the
## driver already committed to the box gets to finish rather than both of them
## waiting for the other and neither of them giving way.
func _crossing_order() -> Array:
	var moving: Array = []
	for id in visuals.keys():
		if String(visuals[id]["state"]) == "cross":
			moving.append(id)
	moving.sort_custom(func(a, b):
		var da := _along(visuals[a])
		var db := _along(visuals[b])
		if absf(da - db) < 0.0001:
			return int(a) < int(b)
		return da > db
	)
	return moving


## Do two car bodies touch, allowing for the margin? Separating-axis test on the two
## rectangles, which is exact for boxes at any angle to each other.
func _bodies_touch(
		pa: Vector3, ya: float, ha: float, wa: float,
		pb: Vector3, yb: float, hb: float, wb: float
) -> bool:
	var delta := Vector2(pb.x - pa.x, pb.z - pa.z)
	if delta.length() > ha + hb + wa + wb + BODY_MARGIN * 2.0 + 0.5:
		return false
	var fwd_a := Vector2(sin(ya), cos(ya))
	var side_a := Vector2(cos(ya), -sin(ya))
	var fwd_b := Vector2(sin(yb), cos(yb))
	var side_b := Vector2(cos(yb), -sin(yb))
	var reach_len_a := ha + BODY_MARGIN
	var reach_wid_a := wa + BODY_MARGIN
	var reach_len_b := hb + BODY_MARGIN
	var reach_wid_b := wb + BODY_MARGIN
	for axis in [fwd_a, side_a, fwd_b, side_b]:
		var n: Vector2 = axis
		var a: float = absf(fwd_a.dot(n)) * reach_len_a + absf(side_a.dot(n)) * reach_wid_a
		var b: float = absf(fwd_b.dot(n)) * reach_len_b + absf(side_b.dot(n)) * reach_wid_b
		if absf(delta.dot(n)) > a + b:
			return false
	return true


## Could this car move to `probe` without touching anybody? Already being close and
## opening the gap up again is allowed, otherwise a car with someone on its bumper
## could never drive away.
func _spot_is_free(id: int, probe: Vector3, probe_yaw: float, here: Vector3) -> bool:
	var me: Dictionary = visuals[id]
	var ha := _half_len(me)
	var wa := _half_wid(me)
	for other_id in visuals.keys():
		if other_id == id:
			continue
		var ov: Dictionary = visuals[other_id]
		var other_node: Node3D = ov["node"]
		var other: Vector3 = other_node.position
		if not _bodies_touch(
			probe, probe_yaw, ha, wa,
			other, deg_to_rad(other_node.rotation_degrees.y), _half_len(ov), _half_wid(ov)
		):
			continue
		if probe.distance_to(other) < here.distance_to(other) - 0.01:
			return false
	return true


## Closest back along the lane that does not put this body inside someone else.
func _lane_back_without_hit(id: int, approach: String, current: float, want: float) -> float:
	if absf(want - current) < 0.001:
		return current
	var yaw := deg_to_rad(_lane_yaw(approach))
	var here := _lane_point(approach, current)
	var step := want
	for _i in range(CLEAR_STEPS):
		var probe := _lane_point(approach, step)
		if _spot_is_free(id, probe, yaw, here):
			return step
		step = (current + step) * 0.5
	return current


## If two cars have already met in the box, the one that can ease backwards
## without hitting anyone does so. Nobody is teleported, and nobody is allowed
## to drive through a body to "unstick" the junction.
func _unstick_crosser(id: int, v: Dictionary, delta: float) -> float:
	if _along(v) < 0.0:
		return 0.0
	if float(v.get("stuck_t", 0.0)) < 0.45:
		return 0.0
	var back := minf(CREEP_SPEED * delta, maxf(0.0, float(v["s"]) - float(v["s_stop"])))
	if back <= 0.0:
		return 0.0
	var here: Vector3 = (v["node"] as Node3D).position
	var at: float = float(v["s"]) - back
	var pose: Array = _pose_at(v, at)
	var probe: Vector3 = pose[0]
	var yaw: float = float(pose[1])
	if _spot_is_free(id, probe, yaw, here):
		v["s"] = at
		v["stuck_t"] = 0.0
	return 0.0


## Largest step this car can take without ending up on top of somebody. The step is
## halved a few times rather than solved exactly — close enough at 60 fps, and the
## worst case is a car easing to a stop a few centimetres early.
func _clear_advance(id: int, v: Dictionary, advance: float) -> float:
	var here: Vector3 = (v["node"] as Node3D).position
	var step := advance
	for _i in range(CLEAR_STEPS):
		var at: float = float(v["s"]) + step
		var pose: Array = _pose_at(v, at)
		var probe: Vector3 = pose[0]
		var yaw: float = float(pose[1])
		if _spot_is_free(id, probe, yaw, here):
			return step
		step *= 0.5
	return 0.0


## Never close to less than MIN_GAP on the car ahead in the same lane. There are no
## separate turning lanes, so a slow right-turner really does hold up the car behind.
func _following_limit(id: int, v: Dictionary) -> float:
	var limit: float = float(v["total"])
	var my_along := _along(v)
	for other_id in visuals.keys():
		if other_id == id:
			continue
		var o: Dictionary = visuals[other_id]
		if o["state"] != "cross" or String(o["approach"]) != String(v["approach"]):
			continue
		var other_along := _along(o)
		if other_along <= my_along:
			continue  # behind me
		limit = minf(limit, other_along - _centre_gap(v, o) + float(v["s_stop"]))
	return limit


func _update_lights() -> void:
	var cols: Dictionary = sim.colours
	var colour_map := {
		"red": Color(0.9, 0.15, 0.1),
		"amber": Color(1.0, 0.65, 0.1),
		"green": Color(0.15, 0.9, 0.25),
	}
	for a in light_meshes.keys():
		var active := String(cols[a])
		var aspects: Dictionary = light_meshes[a]
		for aspect in aspects.keys():
			var lit: bool = String(aspect) == active
			var c: Color = colour_map[aspect] if lit else (colour_map[aspect] as Color).darkened(0.82)
			var mat := StandardMaterial3D.new()
			mat.albedo_color = c
			mat.emission_enabled = lit
			mat.emission = c
			mat.emission_energy_multiplier = 2.4 if lit else 0.0
			(aspects[aspect] as MeshInstance3D).material_override = mat


## Colour for a queue: fine, getting bad, or broken
func _queue_colour(length: int) -> Color:
	if length >= QUEUE_BAD:
		return COL_BAD
	if length >= QUEUE_WARN:
		return COL_WARN
	return COL_GOOD


func _wait_colour(seconds: float) -> Color:
	if seconds >= WAIT_BAD:
		return COL_BAD
	if seconds >= WAIT_WARN:
		return COL_WARN
	return COL_GOOD


## How hard this scenario leans on its busiest approach. Mirrors scenarios.py, where
## the same figure is worked out from the signal timings and asserted in the tests.
func _demand_text() -> String:
	var rates: Dictionary = sim.arrival_rates()
	var busiest := 0.0
	for a in rates.keys():
		busiest = maxf(busiest, float(rates[a]))
	var load := busiest / APPROACH_CAPACITY
	if load > 1.0:
		return "%.0f%% of capacity — more than it can clear" % (load * 100.0)
	return "%.0f%% of capacity" % (load * 100.0)


func _redraw_sparkline() -> void:
	if spark_host == null:
		return
	var box := spark_host.size
	if box.x <= 1.0 or wait_history.size() < 2:
		spark_line.clear_points()
		return
	var peak := 1.0
	for w in wait_history:
		peak = maxf(peak, float(w))
	var points := PackedVector2Array()
	for i in range(wait_history.size()):
		var x: float = box.x * float(i) / float(SPARK_SAMPLES - 1)
		var y: float = box.y - (float(wait_history[i]) / peak) * (box.y - 4.0) - 2.0
		points.append(Vector2(x, y))
	spark_line.points = points


func _update_hud() -> void:
	var snap: Dictionary = sim.snapshot()
	var q: Dictionary = snap["queues"]
	var lights: Dictionary = snap["colours"]
	var comp: Dictionary = snap["queue_composition"]
	var light_colours := {
		"red": COL_BAD, "amber": COL_WARN, "green": COL_GOOD,
	}

	lbl_strategy.text = String(snap["strategy"])
	lbl_scenario.text = String(snap["scenario"])
	lbl_behaviour.text = _behaviour_label(String(snap["behaviour"]))
	lbl_load.text = _demand_text()
	lbl_junction_now.text = "On screen: %s  ·  %s" % [String(snap["strategy"]), _demand_text()]
	lbl_load.add_theme_color_override(
		"font_color", COL_BAD if String(snap["scenario"]) == "Chaos" else Color.WHITE
	)

	# Bars share one scale so the four approaches can be compared at a glance
	var longest := 1
	for a in APPROACHES:
		longest = maxi(longest, int(q[a]) + int(undrawn[a]))
	for a in APPROACHES:
		var row: Dictionary = queue_rows[a]
		var length := int(q[a])
		var hidden := int(undrawn[a])
		var bar: ProgressBar = row["bar"]
		bar.max_value = maxi(10, longest)
		bar.value = length
		(row["fill_style"] as StyleBoxFlat).bg_color = _queue_colour(length)
		(row["dot"] as ColorRect).color = light_colours[String(lights[a])]
		var count: Label = row["count"]
		count.text = "%d waiting" % length
		if hidden > 0:
			count.text += "  (+%d off road)" % hidden
		count.add_theme_color_override("font_color", _queue_colour(length))

	# Live wait includes cars still in the queue. The old number only counted
	# cars that had already left, so a Chaos queue waiting for minutes never
	# showed up and the headline sat around 10 seconds.
	var avg_wait := float(snap["live_waiting_time_s"])
	var done_wait := float(snap["average_waiting_time_s"])
	var longest_wait := float(snap["longest_waiting_time_s"])
	big_wait.text = _fmt_wait(avg_wait)
	big_wait.add_theme_color_override("font_color", _wait_colour(avg_wait))
	big_flow.text = "%.0f" % float(snap["throughput_vehicles_per_hour"])
	if lbl_wait_note != null:
		lbl_wait_note.text = (
			"includes cars still queued  ·  longest %s s  ·  finished-only %s s"
			% [_fmt_wait(longest_wait), _fmt_wait(done_wait)]
		)

	var waiting_right := 0
	for a in comp.keys():
		waiting_right += int(comp[a]["right"])
	lbl_right.text = "%.1f s wait  (%d queued)" % [snap["average_wait_right_s"], waiting_right]
	lbl_red.text = "%d free lefts, %d right turns" % [
		snap["free_left_on_red"], snap["right_turns_on_red"]
	]
	var yielding := 0
	for a in APPROACHES:
		yielding += int((holds[a] as Array).size())
	lbl_giveway.text = "%d now, %d so far" % [yielding, gave_way_total]
	if lbl_phase != null:
		if String(snap["signal_state"]) == "green":
			lbl_phase.text = "%s green  %d s" % [snap["phase_name"], int(snap["green_ticks"])]
		else:
			lbl_phase.text = "%s  %s" % [snap["phase_name"], String(snap["signal_state"]).replace("_", " ")]
	if lbl_turns != null:
		lbl_turns.text = "L %s  ·  S %s  ·  R %s s" % [
			_fmt_wait(float(snap["average_wait_left_s"])),
			_fmt_wait(float(snap["average_wait_straight_s"])),
			_fmt_wait(float(snap["average_wait_right_s"])),
		]
	if lbl_mean_q != null:
		lbl_mean_q.text = "%.1f cars / approach" % float(snap["mean_queue"])
	if not compare_frozen:
		for key in compare_cells.keys():
			for i in range(3):
				if i == strategy_i:
					continue
				var cell: Label = (compare_cells[key] as Array)[i]
				cell.text = "—"
				cell.add_theme_color_override("font_color", Color.WHITE)
		_fill_compare_column(strategy_i, snap)
	lbl_clock.text = "%s   t=%d s   seed=%d" % [
		"paused" if paused else "running", snap["tick"], snap["seed"]
	]
	_redraw_sparkline()
