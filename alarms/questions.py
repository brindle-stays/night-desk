"""What the boards ask Prometheus. The three alarms are the ones of rules.yml."""
ALL, BAD = "desk_answers_total", 'desk_answers_total{result!="good"}'
GOOD = 'desk_answers_total{result="good"}'
COST = "sum by (owner) (increase(desk_cents_total[24h]{})) / 100"
EARLIER = COST.format(" offset 14d")
ENOUGH = f"and sum(increase({ALL}[1h])) > 20"  # one failure of three says nothing


def share(window):
    """Bad answers of all answers in this window."""
    return f"sum(increase({BAD}[{window}])) / sum(increase({ALL}[{window}]))"


def in_a_month(alarm):  # one point is half an hour there: did it ring at all?
    return alarm[0], f"max_over_time(({alarm[1]})[$__interval:1m])"


def so_far(what):  # a counter at the end of the month: it began at zero
    return f"sum(max_over_time({what}[31d]))"


ALARMS = [
    ("old: failed calls", 'sum(rate(desk_calls_total{status!="200"}[5m])) / '
                          "sum(rate(desk_calls_total[5m])) > bool 0.05"),
    ("fast fire", f"(({share('1h')} > bool 0.144) * ({share('5m')} > bool 0.144))"
                  f" {ENOUGH}"),
    ("slow leak", f"(({share('3d')} > bool 0.01) * ({share('9h')} > bool 0.01))"
                  f" and sum(increase({ALL}[9h])) > 200"),
]
LAST_HOUR = ("last hour", f"{share('1h')} / 0.01 {ENOUGH}")
LAST_MINUTES = ("last 5 minutes", f"{share('5m')} / 0.01 {ENOUGH}")
