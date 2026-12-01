extends Node
## Saves screenshots of the running demo, for the project evidence folder.
##
##   godot --path . res://scenes/screenshot.tscn
##
## Needs a real window (not --headless) because it grabs the rendered frame.

const MainScript = preload("res://scripts/main.gd")
const OUT_DIR := "res://../traffic_sim/evidence"
## Sim seconds to build queues before anything is drawn
const WARM_TICKS := 70
## Frames of normal running afterwards, so cars are mid-junction in the picture
const SETTLE_FRAMES := 240

## [file name, camera yaw, camera pitch, camera distance, scenario index]
## yaw 0 looks north from the south side, so the picture matches the layout
## diagram: north at the top, east on the right.
## Scenario 1 is Peak, 3 is Chaos.
const SHOTS := [
	["godot_junction_overview.png", 40.0, 38.0, 34.0, 1],
	# Not fully vertical: looking straight down makes look_at() degenerate and the
	# compass orientation of the picture becomes arbitrary.
	["godot_junction_topdown.png", 0.0, 74.0, 32.0, 1],
	["godot_junction_close.png", 18.0, 22.0, 22.0, 1],
	# Chaos needs a wider shot: the queues are the point, and they run a long way back
	["godot_junction_chaos.png", 40.0, 46.0, 95.0, 3],
]

var main: Node3D


func _ready() -> void:
	main = MainScript.new()
	main.scenario_i = int(SHOTS[0][4])
	main.fixed_seed = 1234  # same traffic every time, so the evidence is repeatable
	add_child(main)
	_run()


## Run the model on ahead so there are real queues, then place the cars in one go.
## Waiting for this in real time would take a minute per screenshot.
func _warm_up() -> void:
	for i in range(WARM_TICKS):
		main.sim.step()
		# Keep the live graph fed while fast-forwarding, or the picture shows an
		# empty chart next to a junction full of traffic
		main._sample_metrics()
	main._update_lanes(0.0, true)
	for i in range(SETTLE_FRAMES):
		await get_tree().process_frame


func _run() -> void:
	await _warm_up()
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	var scenario_now := int(SHOTS[0][4])
	for shot in SHOTS:
		var wanted := int(shot[4])
		if wanted != scenario_now:
			# Switching traffic level restarts the run, so build the queues again
			scenario_now = wanted
			main.scenario_i = wanted
			main._reset_sim()
			await _warm_up()
		main.yaw = shot[1]
		main.pitch = shot[2]
		main.distance = shot[3]
		main._update_camera()
		await _wait_for_busy_junction(2)
		for i in range(2):
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var img := get_viewport().get_texture().get_image()
		var path: String = OUT_DIR + "/" + String(shot[0])
		img.save_png(path)
		print("saved %s" % ProjectSettings.globalize_path(path))
		# Sanity check on the compass: north is -z in Godot's axes
		print("   east at screen %v, north at screen %v" % [
			main.cam.unproject_position(Vector3(12, 0, 0)),
			main.cam.unproject_position(Vector3(0, 0, -12)),
		])
	get_tree().quit()


## Cars actually inside the junction box right now
func _cars_in_junction() -> int:
	var n := 0
	for id in main.visuals.keys():
		var v: Dictionary = main.visuals[id]
		if v["state"] != "cross":
			continue
		var p: Vector3 = (v["node"] as Node3D).position
		var edge: float = MainScript.JUNCTION_HALF + 1.2
		if absf(p.x) < edge and absf(p.z) < edge:
			n += 1
	return n


## Hold the shot until traffic is actually crossing, so the picture shows the
## turning paths rather than an empty box.
func _wait_for_busy_junction(want: int) -> void:
	for i in range(4000):
		if _cars_in_junction() >= want:
			return
		await get_tree().process_frame
