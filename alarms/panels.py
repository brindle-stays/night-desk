"""The kinds of panels on our Grafana boards. Few on a page, and large."""
BLUE, AMBER, GRAY = "#5aa9ff", "#f2a93b", "#8b93a1"


def panel(kind, title, place, queries, fields, options, once=False, step=""):
    """A panel at (column, row, width, height) with its questions to Prometheus."""
    targets = [{"refId": chr(65 + number), "expr": query, "legendFormat": name,
                "instant": once, "range": not once, "interval": step}
               for number, (name, query) in enumerate(queries)]
    return {"type": kind, "title": title, "targets": targets, "options": options,
            "gridPos": dict(zip("xywh", place)),
            "datasource": {"type": "prometheus", "uid": "prometheus"},
            "fieldConfig": {"defaults": fields, "overrides": []}}


def fixed(color, **more):
    return {"color": {"mode": "fixed", "fixedColor": color}} | more


def number(title, column, query, **more):
    """One large number."""
    return panel("stat", title, (column, 0, 8, 3), [("", query)], fixed(BLUE, **more),
                 {"colorMode": "none", "graphMode": "none", "text": {"valueSize": 44},
                  "reduceOptions": {"calcs": ["lastNotNull"]}}, once=True)


def line(title, place, queries, limit):
    """Lines over time, with the limit of the alarm across them."""
    steps = [{"color": "transparent", "value": None}, {"color": AMBER, "value": limit}]
    look = {"lineWidth": 3, "fillOpacity": 0, "showPoints": "never",
            "thresholdsStyle": {"mode": "line"}}
    legend = {"showLegend": len(queries) > 1, "placement": "bottom"}
    made = panel("timeseries", title, place, queries,
                 fixed(BLUE, custom=look, min=0, unit="none",
                       thresholds={"mode": "absolute", "steps": steps}),
                 {"legend": legend})
    if len(queries) > 1:  # the second line is gray and dashed
        made["fieldConfig"]["overrides"] = [{
            "matcher": {"id": "byName", "options": queries[1][0]}, "properties": [
                {"id": "color", "value": {"mode": "fixed", "fixedColor": GRAY}},
                {"id": "custom.lineStyle", "value": {"fill": "dash", "dash": [8, 8]}}]}]
    return made


def on_off(title, place, queries):
    """One bar for each alarm: dark while it is quiet, amber while it rings."""
    words = [{"type": "value", "options": {"0": {"text": "quiet", "color": "#2a2f37"},
                                           "1": {"text": "rings", "color": AMBER}}}]
    return panel("state-timeline", title, place, queries,
                 {"mappings": words, "custom": {"fillOpacity": 90, "lineWidth": 0}},
                 {"showValue": "never", "rowHeight": 0.8, "mergeValues": True,
                  "legend": {"showLegend": True, "placement": "bottom"}})


def bars(title, place, query, **more):
    """One bar for each day."""
    look = {"drawStyle": "bars", "fillOpacity": 90, "lineWidth": 0, "barAlignment": 0}
    return panel("timeseries", title, place, [("all owners", query)],
                 fixed(BLUE, custom=look, min=0, **more),
                 {"legend": {"showLegend": False}}, step="1d")


def ranking(title, place, query):
    """The largest first, each with its bar and its number."""
    return panel("bargauge", title, place, [("{{owner}}", query)],
                 fixed(BLUE, decimals=1, min=0),
                 {"orientation": "horizontal", "displayMode": "basic",
                  "text": {"titleSize": 16, "valueSize": 22},
                  "reduceOptions": {"calcs": ["lastNotNull"]}}, once=True)
