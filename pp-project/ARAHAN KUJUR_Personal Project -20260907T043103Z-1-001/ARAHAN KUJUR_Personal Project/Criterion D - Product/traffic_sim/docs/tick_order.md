# Tick order (1 simulated second)

```
1. Arrivals     — random vehicles join approach queues, each with a turn intention
2. Signal       — controller updates green / yellow / all-red
3. Movement     — the front vehicle of each lane is served if it has cleared its service time
4. Metrics      — sample queue lengths; waiting times already tracked on queued vehicles
```

## Turning movements

Every vehicle is given a movement when it arrives: `left`, `straight` or `right`
(default split 25 / 55 / 20). India drives on the left, so a **left** turn does not
cross oncoming traffic and a **right** turn does.

There are no separate turning lanes, so each approach is one shared queue. The
front vehicle needs a **service time** to clear the stop line:

| Movement | Ticks on green | Ticks entering on red |
|---|---|---|
| left | 1 | 2 |
| straight | 1 | 2 |
| right | 2 | 2 |

Because the queue is first-in-first-out, a right-turner at the front holds up
everyone behind it for an extra second. That is the modelled cost of having no
turn pockets.

## Driver behaviour modes

Scenarios change *how many* cars arrive. Behaviour modes change what drivers do
when their light is red:

| Mode | Free left on red | Jump red after (s) | Share who jump |
|---|---|---|---|
| Rule-following | no | 0 | 0 |
| Free-left | yes | 0 | 0 |
| Real-world (shown as Realistic in 3D) | yes | 25 | 0.35 |

Rule-following is green-go / red-stop: left turns still happen, but only on green.
Free-left is the only mode that lets lefts filter on red, and they wait for a gap
in the box (no send-anyway timeout). Realistic keeps that free left, and a small
fixed share of right-turners who have already waited 25 seconds at a red may jump
once. Straight-through vehicles never move on red.

A vehicle can only leave on red if the behaviour mode permits it, and the reason
is recorded (`free_left_on_red` or `right_turns_on_red`). Straight-through
vehicles are never allowed to move on red, so `red_light_violations` stays 0 and
still works as a check that the model is behaving correctly.

Arrivals, turn choices and red-light decisions each use their own random stream
derived from the run seed. One seed therefore produces identical traffic and
identical turn intentions in every behaviour mode — only obedience changes.
