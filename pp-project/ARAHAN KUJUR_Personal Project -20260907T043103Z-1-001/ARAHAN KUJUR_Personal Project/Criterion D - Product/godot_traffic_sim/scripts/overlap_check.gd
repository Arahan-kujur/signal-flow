extends Node
## Headless self-check: no two cars may ever overlap, and no car may leave the road.
##
##   godot --headless --path . res://scenes/overlap_check.tscn
##
## Runs every strategy x behaviour x seed combination and reports the closest the
## cars ever got. Written because "it looks fine" is not evidence.
##
## The seeds are fixed rather than random so a failure can actually be reproduced —
## the first version of this check picked its own traffic each run and a fault in
## the free-left mode only showed up every third run.

const MainScript = preload("res://scripts/main.gd")

const CAR_WIDTH := 1.5
const CAR_LENGTH := 2.9
## The simulation is stepped by hand at a fixed 60 frames a second instead of being
## left to run on render frames. Headless Godot renders as fast as it can, so the
## frames were worth about a millisecond each and 900 of them did not add up to
## enough traffic to test anything.
const STEP := 1.0 / 60.0
const STEPS_PER_CASE := 2400  # 40 simulated seconds
const SEEDS := [1234, 4321, 777]
## Scenario indices to test: 1 is Peak, 3 is Chaos. Chaos matters most — it puts
## more cars in the junction than it can clear, which is exactly the condition
## under which cars would start clipping through each other if the rules were wrong.
const SCENARIO_CASES := [1, 3]

var main: Node3D
var cases: Array = []
var case_i := 0
var overlaps := 0
var off_road := 0
var closest := INF
var closest_case := ""
var checks := 0
## Cars that made it right through. Counted because a junction where nobody ever
## overlaps because nobody ever moves would otherwise pass this check.
var cleared := 0
## Cars that had to wait at the stop line for a conflicting car to clear. If this
## were zero the give-way rule would never actually be doing anything.
var gave_way := 0
var seen: Dictionary = {}
var worst_case_cleared := 1 << 30
var quietest_case := ""
## Longest a car sat in the middle of the junction without moving. A car waiting at
## the stop line is normal; a car frozen halfway round a turn is a gridlock.
var longest_stall := 0.0
var stall_case := ""
var stall_clock: Dictionary = {}
var last_s: Dictionary = {}
var case_stall_max := 0.0


func _ready() -> void:
	for s in range(3):
		for b in range(3):
			for seed_value in SEEDS:
				for scenario in SCENARIO_CASES:
					cases.append([s, b, seed_value, scenario])
	for i in range(cases.size()):
		case_i = i
		_run_case()
	_report()
	get_tree().quit(1 if (overlaps > 0 or off_road > 0 or worst_case_cleared <= 0) else 0)


func _case_name() -> String:
	var c: Array = cases[case_i]
	return "%s / %s / %s / seed %d" % [
		MainScript.SCENARIOS[c[3]], MainScript.STRATEGIES[c[0]],
		MainScript.BEHAVIOURS[c[1]], c[2],
	]


func _run_case() -> void:
	main = MainScript.new()
	# Set before add_child so _ready() picks them up
	main.strategy_i = cases[case_i][0]
	main.behaviour_i = cases[case_i][1]
	main.fixed_seed = cases[case_i][2]
	main.scenario_i = cases[case_i][3]
	add_child(main)
	# The engine would call _process with its own tiny delta as well
	main.set_process(false)
	seen.clear()
	stall_clock.clear()
	last_s.clear()
	case_stall_max = 0.0

	for _step in range(STEPS_PER_CASE):
		main._process(STEP)
		_check()
		_watch_for_stalls()

	var got_through := 0
	for id in seen.keys():
		if not main.visuals.has(id):
			got_through += 1
	cleared += got_through
	if got_through < worst_case_cleared:
		worst_case_cleared = got_through
		quietest_case = _case_name()
	gave_way += main.gave_way_total
	print("%-58s cleared %3d, on screen %2d, gave way %3d, worst stall %.1fs" % [
		_case_name(), got_through, main.visuals.size(), main.gave_way_total, case_stall_max
	])
	remove_child(main)
	main.free()


## Time each crossing car has spent not moving, so a frozen junction is visible
## rather than just showing up as a low throughput number.
func _watch_for_stalls() -> void:
	for id in main.visuals.keys():
		var v: Dictionary = main.visuals[id]
		if String(v["state"]) != "cross":
			continue
		var s := float(v["s"])
		if last_s.has(id) and s - float(last_s[id]) < 0.001:
			stall_clock[id] = float(stall_clock.get(id, 0.0)) + STEP
		else:
			stall_clock[id] = 0.0
		last_s[id] = s
		case_stall_max = maxf(case_stall_max, float(stall_clock[id]))
		if float(stall_clock[id]) > longest_stall:
			longest_stall = float(stall_clock[id])
			stall_case = "%s (car #%d %s/%s)" % [
				_case_name(), id, v["approach"], v["movement"]
			]


func _check() -> void:
	var cars: Array = []
	for id in main.visuals.keys():
		var v: Dictionary = main.visuals[id]
		var node: Node3D = v["node"]
		seen[id] = true
		cars.append([
			node.position, deg_to_rad(node.rotation_degrees.y),
			"#%d %s %s/%s" % [id, v["state"], v["approach"], v["movement"]],
		])

	for i in range(cars.size()):
		var pos: Vector3 = cars[i][0]
		# On the road means on one of the two carriageways (the junction is both)
		if absf(pos.x) > MainScript.ROAD_HALF and absf(pos.z) > MainScript.ROAD_HALF:
			off_road += 1
		for j in range(i + 1, cars.size()):
			checks += 1
			var d: float = (pos - (cars[j][0] as Vector3)).length()
			if d < closest:
				closest = d
				closest_case = _case_name()
			if _boxes_overlap(pos, cars[i][1], cars[j][0], cars[j][1]):
				overlaps += 1
				if overlaps <= 8:
					print("OVERLAP %s: %s at %v <-> %s at %v (gap %.3f)" % [
						_case_name(), cars[i][2], pos, cars[j][2], cars[j][0], d
					])


## Separating-axis test on two rotated rectangles in the XZ plane.
func _boxes_overlap(pa: Vector3, ya: float, pb: Vector3, yb: float) -> bool:
	var fwd_a := Vector2(sin(ya), cos(ya))
	var right_a := Vector2(cos(ya), -sin(ya))
	var fwd_b := Vector2(sin(yb), cos(yb))
	var right_b := Vector2(cos(yb), -sin(yb))
	var delta := Vector2(pb.x - pa.x, pb.z - pa.z)
	var hl := CAR_LENGTH * 0.5
	var hw := CAR_WIDTH * 0.5
	for axis in [fwd_a, right_a, fwd_b, right_b]:
		var n: Vector2 = axis
		var reach_a: float = absf(fwd_a.dot(n)) * hl + absf(right_a.dot(n)) * hw
		var reach_b: float = absf(fwd_b.dot(n)) * hl + absf(right_b.dot(n)) * hw
		if absf(delta.dot(n)) > reach_a + reach_b:
			return false  # separating axis found
	return true


func _report() -> void:
	print("--- overlap check ---")
	print("cases: %d x %d simulated seconds" % [cases.size(), int(STEPS_PER_CASE * STEP)])
	print("pairwise checks: %d" % checks)
	print("closest two cars ever came (centre to centre): %.3f in %s" % [closest, closest_case])
	print("car body is %.1f long, %.1f wide" % [CAR_LENGTH, CAR_WIDTH])
	print("overlapping pairs: %d" % overlaps)
	print("cars off the road: %d" % off_road)
	print("cars that drove right through: %d (fewest in one case: %d in %s)" % [
		cleared, worst_case_cleared, quietest_case
	])
	print("cars that gave way at the stop line: %d" % gave_way)
	print("longest a car sat still mid-crossing: %.1fs%s" % [
		longest_stall, "" if stall_case == "" else " — " + stall_case
	])
	var stalled: bool = worst_case_cleared <= 0 or longest_stall > 12.0
	if stalled:
		print("NOTE: traffic stopped moving — see the per-case lines above")
	print("RESULT: %s" % ("FAIL" if (overlaps > 0 or off_road > 0 or stalled) else "PASS"))
