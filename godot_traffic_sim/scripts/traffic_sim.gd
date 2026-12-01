extends RefCounted
## Discrete-time traffic junction simulation with per-vehicle IDs for smooth visuals.
## Mirrors the Python model in ../traffic_sim/sim/ (turning movements + driver behaviour).

const APPROACHES := ["N", "E", "S", "W"]
const PHASE_NS := ["N", "S"]
const PHASE_EW := ["E", "W"]

const MIN_GREEN := 12
const MAX_GREEN := 45
const PASSAGE_GAP := 3
const YELLOW := 3
const ALL_RED := 1
const FIXED_GREEN := 25
const DISCHARGE_PER_TICK := 1

const VEHICLE_KINDS := ["car", "truck", "bus"]
const FLEET_DEFAULT := {"car": 0.80, "truck": 0.12, "bus": 0.08}
const KIND_SERVICE_EXTRA := {"car": 0, "truck": 1, "bus": 2}
const KIND_FREE_LEFT := {"car": true, "truck": false, "bus": false}
const KIND_MAY_JUMP := {"car": true, "truck": false, "bus": false}

## India drives on the LEFT: a left turn does not cross oncoming traffic, a right turn does.
const MOVEMENTS := ["left", "straight", "right"]
const TURN_SPLIT := {"left": 0.25, "straight": 0.55, "right": 0.20}
## Ticks the front vehicle needs to clear the stop line (no separate turning lanes)
const SERVICE_GREEN := {"left": 1, "straight": 1, "right": 2}
const SERVICE_ON_RED := {"left": 2, "straight": 2, "right": 2}
## Which side of the junction each movement leaves by
const TURN_DESTINATION := {
	"N": {"straight": "S", "left": "E", "right": "W"},
	"S": {"straight": "N", "left": "W", "right": "E"},
	"E": {"straight": "W", "left": "S", "right": "N"},
	"W": {"straight": "E", "left": "N", "right": "S"},
}

## Driver behaviour modes: how closely drivers obey a red light
const BEHAVIOURS := ["Rule-following", "Free-left", "Real-world"]
const FREE_LEFT_ON_RED := {
	"Rule-following": false, "Free-left": true, "Real-world": true,
}
## Seconds at the front of a red before a right-turner may jump. 0 = never.
const RIGHT_JUMP_AFTER := {
	"Rule-following": 0, "Free-left": 0, "Real-world": 25,
}
## Of those who reach that wait, the share that jump. Rolled once, not every tick.
const RIGHT_JUMP_SHARE := {
	"Rule-following": 0.0, "Free-left": 0.0, "Real-world": 0.35,
}

## Separate streams so one seed gives identical traffic under every behaviour mode
const TURN_SEED_OFFSET := 10000
const COMPLIANCE_SEED_OFFSET := 20000
const FLEET_SEED_OFFSET := 30000

var strategy: String = "fixed-time"
var scenario: String = "Peak"
var behaviour: String = "Rule-following"
var seed: int = 1
var min_green: int = MIN_GREEN
var fleet: Dictionary = {}
var rng: RandomNumberGenerator
var turn_rng: RandomNumberGenerator
var compliance_rng: RandomNumberGenerator
var fleet_rng: RandomNumberGenerator

var tick: int = 0
var next_vehicle_id: int = 1
var phase_index: int = 0
var signal_state: String = "green"
var state_ticks: int = 0
var green_ticks: int = 0
var colours: Dictionary = {}
## approach -> Array of { "id": int, "wait": int, "movement": String, "service": int, "permit": String }
var queues: Dictionary = {}
var arrivals_this_tick: Dictionary = {}
var gap_idle: int = 0
## Total green ticks and phase changes, so two strategies can be compared on
## how much time they actually give to traffic versus how often they swap.
var green_total: int = 0
var phase_changes: int = 0

## Vehicles that left a queue this tick (for crossing animation)
var just_exited: Array = []
## Vehicles that spawned this tick
var just_spawned: Array = []

var completed_waits: Array = []
var waits_by_movement: Dictionary = {}
var queue_samples: Array = []
var vehicles_exited: int = 0
var red_violations: int = 0
var free_left_on_red: int = 0
var right_turns_on_red: int = 0


func _init(p_strategy: String = "fixed-time", p_scenario: String = "Peak",
		p_seed: int = 1, p_behaviour: String = "Rule-following") -> void:
	strategy = p_strategy
	scenario = p_scenario
	behaviour = p_behaviour
	seed = p_seed
	rng = RandomNumberGenerator.new()
	rng.seed = p_seed
	turn_rng = RandomNumberGenerator.new()
	turn_rng.seed = p_seed + TURN_SEED_OFFSET
	compliance_rng = RandomNumberGenerator.new()
	compliance_rng.seed = p_seed + COMPLIANCE_SEED_OFFSET
	fleet_rng = RandomNumberGenerator.new()
	fleet_rng.seed = p_seed + FLEET_SEED_OFFSET
	fleet = FLEET_DEFAULT.duplicate()
	min_green = MIN_GREEN
	for a in APPROACHES:
		queues[a] = []
		colours[a] = "red"
	for m in MOVEMENTS:
		waits_by_movement[m] = []
	_apply_colours()


func set_custom(p_fleet: Dictionary, p_min_green: int, p_rates: Dictionary = {}) -> void:
	fleet = p_fleet.duplicate()
	min_green = p_min_green
	custom_rates = p_rates.duplicate()


## Arrival rates typed in by the user for "Your road" (cars a minute / 60 per road).
## Only used when the scenario is "Your road".
var custom_rates: Dictionary = {}


## Mean arrivals per simulated second, per approach.
##
## These numbers must stay identical to sim/scenarios.py on the Python side, or the
## demo shows different traffic from the graphs. They used to disagree — the demo
## was running about 20% lighter than the experiments — which is why
## tests/test_scenario_rates.py now reads this function and compares it.
##
## One approach can discharge roughly 0.36 vehicles a second, so Chaos at 0.40 is
## deliberately more than the junction can ever clear.
const ARRIVAL_RATES := {
	"Normal": {"N": 0.12, "E": 0.12, "S": 0.12, "W": 0.12},
	"Peak": {"N": 0.20, "E": 0.20, "S": 0.20, "W": 0.20},
	"Uneven": {"N": 0.28, "E": 0.10, "S": 0.10, "W": 0.10},
	"Chaos": {"N": 0.40, "E": 0.40, "S": 0.40, "W": 0.40},
}


func arrival_rates() -> Dictionary:
	if scenario == "Your road" and not custom_rates.is_empty():
		return custom_rates
	if ARRIVAL_RATES.has(scenario):
		return ARRIVAL_RATES[scenario]
	return ARRIVAL_RATES["Normal"]


func active_phase() -> Array:
	return PHASE_NS if phase_index == 0 else PHASE_EW


func _apply_colours() -> void:
	for a in APPROACHES:
		colours[a] = "red"
	if signal_state == "green":
		for a in active_phase():
			colours[a] = "green"
	elif signal_state == "yellow":
		for a in active_phase():
			colours[a] = "amber"


func queue_lengths() -> Dictionary:
	var out := {}
	for a in APPROACHES:
		out[a] = queues[a].size()
	return out


func queue_composition() -> Dictionary:
	var out := {}
	for a in APPROACHES:
		var counts := {"left": 0, "straight": 0, "right": 0}
		for v in queues[a]:
			counts[v["movement"]] = int(counts[v["movement"]]) + 1
		out[a] = counts
	return out


## Flat list of queued vehicles with approach + index (0 = front / stop line)
func queued_vehicles() -> Array:
	var out: Array = []
	for a in APPROACHES:
		var q: Array = queues[a]
		for i in range(q.size()):
			var v: Dictionary = q[i]
			out.append({
				"id": int(v["id"]),
				"approach": a,
				"index": i,
				"wait": int(v["wait"]),
				"movement": String(v["movement"]),
				"kind": String(v.get("kind", "car")),
			})
	return out


func _pick_movement() -> String:
	var roll := turn_rng.randf()
	var cumulative := 0.0
	for m in MOVEMENTS:
		cumulative += float(TURN_SPLIT[m])
		if roll < cumulative:
			return m
	return "straight"


func _pick_kind() -> String:
	var roll := fleet_rng.randf()
	var cumulative := 0.0
	for k in VEHICLE_KINDS:
		cumulative += float(fleet.get(k, 0.0))
		if roll < cumulative:
			return k
	return "car"


func _service_needed(v: Dictionary, green: bool) -> int:
	var kind := String(v.get("kind", "car"))
	var movement := String(v["movement"])
	var extra := int(KIND_SERVICE_EXTRA.get(kind, 0))
	if green:
		return maxi(1, int(SERVICE_GREEN[movement]) + extra)
	return maxi(1, int(SERVICE_ON_RED[movement]) + extra)


func _set_state(s: String) -> void:
	var was := signal_state
	signal_state = s
	state_ticks = 0
	if s == "green":
		green_ticks = 0
		if was == "all_red":
			phase_changes += 1
	_apply_colours()


func _switch_phase() -> void:
	phase_index = 1 - phase_index
	_set_state("green")
	gap_idle = 0


func step() -> void:
	just_exited.clear()
	just_spawned.clear()
	_spawn()
	_update_signal()
	_move()
	_age_waits()
	_sample_queues()
	tick += 1


func _spawn() -> void:
	arrivals_this_tick = {"N": 0, "E": 0, "S": 0, "W": 0}
	var rates := arrival_rates()
	for a in APPROACHES:
		if rng.randf() < float(rates[a]):
			var vid := next_vehicle_id
			next_vehicle_id += 1
			var movement := _pick_movement()
			var kind := _pick_kind()
			var veh := {"id": vid, "wait": 0, "movement": movement, "kind": kind, "service": 0, "permit": "", "jump_checked": false}
			queues[a].append(veh)
			arrivals_this_tick[a] = 1
			just_spawned.append({
				"id": vid, "approach": a, "index": queues[a].size() - 1, "movement": movement, "kind": kind,
			})


func _age_waits() -> void:
	for a in APPROACHES:
		var q: Array = queues[a]
		for i in range(q.size()):
			q[i]["wait"] = int(q[i]["wait"]) + 1


## Decide whether this driver enters the junction against a red light.
func _red_permission(v: Dictionary) -> String:
	var movement := String(v["movement"])
	var kind := String(v.get("kind", "car"))
	if movement == "left" and bool(FREE_LEFT_ON_RED[behaviour]) and bool(KIND_FREE_LEFT.get(kind, true)):
		return "free-left"
	var after := int(RIGHT_JUMP_AFTER[behaviour])
	if movement == "right" and after > 0 and bool(KIND_MAY_JUMP.get(kind, false)):
		if int(v["wait"]) < after:
			return ""
		if bool(v.get("jump_checked", false)):
			return ""
		v["jump_checked"] = true
		if compliance_rng.randf() < float(RIGHT_JUMP_SHARE[behaviour]):
			return "right-on-red"
	return ""


func _move() -> void:
	for a in APPROACHES:
		var served := 0
		while served < DISCHARGE_PER_TICK:
			if queues[a].is_empty():
				break
			var v: Dictionary = queues[a][0]
			var movement := String(v["movement"])
			var green: bool = colours[a] == "green"
			var needed := 0
			if green:
				needed = _service_needed(v, true)
			else:
				if String(v["permit"]) == "":
					v["permit"] = _red_permission(v)
				if String(v["permit"]) == "":
					break  # front vehicle waits, so the whole lane waits
				needed = _service_needed(v, false)

			v["service"] = int(v["service"]) + 1
			if int(v["service"]) < needed:
				break  # still occupying the stop line this tick

			queues[a].pop_front()
			var wait := int(v["wait"])
			completed_waits.append(wait)
			waits_by_movement[movement].append(wait)
			vehicles_exited += 1
			var permit := String(v["permit"])
			if not green:
				if permit == "free-left":
					free_left_on_red += 1
				elif permit == "right-on-red":
					right_turns_on_red += 1
				else:
					red_violations += 1
			just_exited.append({
				"id": int(v["id"]),
				"approach": a,
				"wait": wait,
				"movement": movement,
				"kind": String(v.get("kind", "car")),
				"on_red": not green,
			})
			served += 1


func _sample_queues() -> void:
	var lengths := queue_lengths()
	var total := 0.0
	for a in APPROACHES:
		total += float(lengths[a])
	queue_samples.append(total / float(APPROACHES.size()))


func _phase_queue(phase: Array) -> int:
	var n := 0
	for a in phase:
		n += queues[a].size()
	return n


func _update_signal() -> void:
	state_ticks += 1
	if signal_state == "green":
		green_ticks += 1
		green_total += 1
	match strategy:
		"fixed-time":
			_ctrl_fixed()
		"queue-responsive":
			_ctrl_queue()
		"vehicle-actuated":
			_ctrl_gap()
		_:
			_ctrl_fixed()


func _ctrl_fixed() -> void:
	if signal_state == "green":
		if green_ticks >= FIXED_GREEN:
			_set_state("yellow")
	elif signal_state == "yellow":
		if state_ticks >= YELLOW:
			_set_state("all_red")
	elif signal_state == "all_red":
		if state_ticks >= ALL_RED:
			_switch_phase()


func _ctrl_queue() -> void:
	if signal_state == "green":
		var active := _phase_queue(active_phase())
		var other_phase: Array = PHASE_EW if phase_index == 0 else PHASE_NS
		var other := _phase_queue(other_phase)
		if green_ticks >= MAX_GREEN or (green_ticks >= min_green and other > active):
			_set_state("yellow")
	elif signal_state == "yellow":
		if state_ticks >= YELLOW:
			_set_state("all_red")
	elif signal_state == "all_red":
		if state_ticks >= ALL_RED:
			var q0 := _phase_queue(PHASE_NS)
			var q1 := _phase_queue(PHASE_EW)
			phase_index = 0 if q0 >= q1 else 1
			_set_state("green")
			gap_idle = 0


func _ctrl_gap() -> void:
	if signal_state == "green":
		var arrived := false
		for a in active_phase():
			if int(arrivals_this_tick.get(a, 0)) > 0:
				arrived = true
				break
		gap_idle = 0 if arrived else gap_idle + 1
		if green_ticks >= MAX_GREEN or (green_ticks >= min_green and gap_idle >= PASSAGE_GAP):
			_set_state("yellow")
			gap_idle = 0
	elif signal_state == "yellow":
		if state_ticks >= YELLOW:
			_set_state("all_red")
	elif signal_state == "all_red":
		if state_ticks >= ALL_RED:
			_switch_phase()


func _mean(values: Array) -> float:
	if values.is_empty():
		return 0.0
	var total := 0.0
	for v in values:
		total += float(v)
	return total / float(values.size())


## Mean wait of every vehicle that has finished queueing. That is the number the
## Python experiments use. It is not what you see on screen: a car still sitting
## in the queue has not finished, so a two-minute wait at the back of Chaos never
## enters this average until that car finally moves.
func average_wait_s() -> float:
	return _mean(completed_waits)


## Waits of cars that are still in a queue right now.
func unfinished_waits() -> Array:
	var out: Array = []
	for a in APPROACHES:
		for v in queues[a]:
			out.append(int(v["wait"]))
	return out


## What the picture is actually doing: finished cars plus everyone still waiting.
## In Chaos this climbs, because the cars you can see waiting for minutes are
## counted instead of being ignored until they leave.
func live_wait_s() -> float:
	var all: Array = completed_waits.duplicate()
	all.append_array(unfinished_waits())
	return _mean(all)


func longest_wait_s() -> float:
	var longest := 0.0
	for w in completed_waits:
		longest = maxf(longest, float(w))
	for w in unfinished_waits():
		longest = maxf(longest, float(w))
	return longest


func snapshot() -> Dictionary:
	var hours := maxf(float(maxi(tick, 1)) / 3600.0, 0.0000001)
	return {
		"tick": tick,
		"strategy": strategy,
		"scenario": scenario,
		"behaviour": behaviour,
		"seed": seed,
		"queues": queue_lengths(),
		"queue_composition": queue_composition(),
		"colours": colours.duplicate(),
		"signal_state": signal_state,
		"average_waiting_time_s": _mean(completed_waits),
		"live_waiting_time_s": live_wait_s(),
		"longest_waiting_time_s": longest_wait_s(),
		"average_queue_length_vehicles": _mean(queue_samples),
		"average_wait_left_s": _mean(waits_by_movement["left"]),
		"average_wait_straight_s": _mean(waits_by_movement["straight"]),
		"average_wait_right_s": _mean(waits_by_movement["right"]),
		"throughput_vehicles_per_hour": float(vehicles_exited) / hours,
		"vehicles_exited": vehicles_exited,
		"mean_queue": _mean(queue_samples),
		"green_share": float(green_total) / float(maxi(tick, 1)),
		"phase_changes": phase_changes,
		"green_ticks": green_ticks,
		"phase_name": "N–S" if phase_index == 0 else "E–W",
		"free_left_on_red": free_left_on_red,
		"right_turns_on_red": right_turns_on_red,
		"red_violations": red_violations,
		"vehicles": queued_vehicles(),
		"just_spawned": just_spawned.duplicate(true),
		"just_exited": just_exited.duplicate(true),
	}
