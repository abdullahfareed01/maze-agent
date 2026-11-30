# Final Maze Exploration Report

## Result

- **Exit found:** Room 35
- **Secret message:** “Welcome to the start of the course! Prepare for 3 intensive weeks ahead.”
- **Maze homepage:** <https://maze.edwarddonner.com/>

## Recorded run

- **Successful webpage calls:** 12, including the homepage
- **Room-page visits:** 11, including revisits
- **Unique rooms visited:** 9
- **Tokens reported by the API:** 29,998
- **Maximum tool calls:** 30

### Room visit path

`1 → 14 → 62 → 39 → 71 → 39 → 62 → 48 → 83 → 25 → 35`

The route includes backtracking from Room 71 through Rooms 39 and 62. Rooms
39 and 62 were each visited twice. The agent reached the exit without exploring
the branches to Rooms 27 and 56.

## Discovered connections

```text
Room 1:  North → 14; East → 27 (not visited)
Room 14: South → 1; North → 62
Room 62: South → 14; North → 39; East → 48
Room 39: South → 62; East → 71
Room 71: West → 39 (dead end)
Room 48: West → 62; East → 83
Room 83: West → 48; North → 25; East → 56 (not visited)
Room 25: South → 83; East → 35
Room 35: Exit
```

![Map of the discovered maze connections](maze_map.png)

## Reflection

The agent revisited Rooms 39 and 62 while backtracking from the dead end at
Room 71. Those repeats were part of returning to a known junction, rather than
evidence by themselves that it was lost. A Python visit log makes repeats
visible, and the fixed tool-call limit prevents endless exploration. The
notebook asks the model to report each room and its current map, while Python
records the route, connections, call count, and token usage.
