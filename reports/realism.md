# Realism checks

Produced by `uv run python -m pipeline.checks`.

| Check | Rule | Violations |
|---|---|---|
| slopes | Slope of each track segment <= maximum slope of the line. | 0 |
| horizontal_platforms | Horizontal platforms; tracks along a platform horizontal (10 cm tolerance per section). | 0 |
| crossings | Vertical order at crossings consistent with the retained source, with the required clearance. | 0 |
| ground_and_water | Elevated above the ground, underground below the ground, tunnels below the water bed. | 0 |
| nothing_above_terrain | No underground object (all layers) above the terrain. | 0 |
| depths | Rail depth within the sourced range of the structure family, widened by 20 %. | 0 |
| floor_levels_ordered | Within a hub, levels are stacked in order: a lower level has a lower altitude. | 0 |
| corridors_and_time | Walking lengths compatible with the published transfer times (0.4 to 1.8 m/s). | 0 |
| dimensions | Object dimensions within the gauge ranges. | 0 |
| labels | No inferred value passes for a measurement: every altitude has a method, a sigma, a source or rule. | 0 |
| catacombs_outside_structures | The catacombs route does not intersect in volume any track, platform, corridor or hall of the network. | 0 |

OSM vertical orders abandoned as untenable (listed exceptions): 2.

