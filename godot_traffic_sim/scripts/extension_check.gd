extends SceneTree
## Headless check for the features added after the deadline:
##   godot --headless --path . --script res://scripts/extension_check.gd
## Fails (exit code 1) if "Your road" counts, the verdict on them, or the race break.

var main
var frames := 0
var stage := 0
var failures: Array = []


func _initialize() -> void:
	main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)


func _check(ok: bool, what: String) -> void:
	print(("PASS  " if ok else "FAIL  ") + what)
	if not ok:
		failures.append(what)


func _process(_delta: float) -> bool:
	frames += 1
	if frames < 5:
		return false
	match stage:
		0:
			# 30 cars a minute on North, 6 on the others: one road past capacity
			main.road_spins["N"].value = 30
			for a in ["E", "S", "W"]:
				main.road_spins[a].value = 6
			main._use_counts()
			_check(main.SCENARIOS[main.scenario_i] == "Your road", "Use my counts selects Your road")
			var r: Dictionary = main.sim.arrival_rates()
			_check(absf(float(r["N"]) - 0.5) < 1e-6 and absf(float(r["E"]) - 0.1) < 1e-6,
				"model uses the typed counts (N 0.50/s, E 0.10/s)")
			main._start_verdict()
			stage = 1
		1:
			if main.verdict_jobs.is_empty() and main.verdict_best >= 0:
				var text: String = main.lbl_result_verdict.text
				_check(text.length() > 20, "verdict finished on Your road")
				_check(text.contains("More cars arrive than this junction can clear"),
					"over-capacity road is recognised from the typed counts")
				print("   verdict: " + text)
				main._choose_scenario(3)  # Chaos
				main._start_race()
				stage = 2
		2:
			main._advance_race(1000.0)  # far enough to finish the race
			var t: int = int(main.race_sims[0].tick)
			_check(t == main.RACE_TICKS, "race runs all three methods to 10 minutes")
			var seeds_match: bool = main.race_sims[0].seed == main.race_sims[1].seed \
				and main.race_sims[1].seed == main.race_sims[2].seed
			_check(seeds_match, "all three racers share one seed (same cars)")
			print("   race: " + String(main.lbl_race_note.text))
			for i in range(3):
				print("   %s  %s" % [main.STRATEGY_NAMES[i], main.race_waits[i].text])
			print("RESULT: %s" % ("all passed" if failures.is_empty() else "%d failed" % failures.size()))
			quit(0 if failures.is_empty() else 1)
	return false
