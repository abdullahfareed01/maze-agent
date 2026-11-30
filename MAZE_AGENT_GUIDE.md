# Maze Agent: Project Guide

## Short summary

This project is a maze explorer built around an AI model that can call a Python
function. The maze website describes each room and provides links to doors.
The model chooses a page to open. Python fetches that page and returns its text
to the model. Repeating this exchange lets the model explore until it reports
the exit.

The important idea is **tool calling**: the model proposes an action, but Python
performs it. In this project the one tool is `open_webpage(url)`.

## Which files matter

- [`simple_maze_agent.py`](simple_maze_agent.py) is a shorter, linear version
  of the core tool-calling agent. It combines the notebook's setup and repeated
  manual calls into one loop.
- [`agent_tools.ipynb`](agent_tools.ipynb) is the cleaned, 12-cell walkthrough
  of the setup and agent loop. Running all cells starts a live maze run.
- [`maze_agent.ipynb`](maze_agent.ipynb) is a small early prototype. Its main
  useful parts are the webpage fetch function and the first page inspection.
- [`maze_map.ipynb`](maze_map.ipynb) has no cells; it is an empty notebook.
- `output/` contains a saved report, run log, and map image from a prior run.

## Main architecture

```text
Maze webpage
    ↓ page text
Python open_webpage tool ← model chooses URL
    ↓ tool result
Conversation history → model chooses the next action
    ↺ repeat until exit or call limit
```

The notebook has five main code pieces:

1. **Configuration:** Load the OpenRouter API key and select a model.
2. **Tool schema:** Tell the model it may call `open_webpage` with a URL.
3. **Instructions and history:** The system prompt describes the maze task;
   `messages` stores the instructions, decisions, and page results.
4. **Agent loop:** Ask the model for a response, execute each requested page
   call, append its result, and ask again.
5. **Room reports and run summary:** Display each opened room and its mini-map,
   then show the full path, revisits, page/step counts, token usage, and final
   model response in Markdown.

The model plans the next move from the conversation, while Python validates
and fetches pages, records room visits, and extracts numbered room links to
draw the observed map. The model's room-by-room notes provide the descriptions
and explain its navigation choices.

## How to explain the core to a mentor

> "I connected a language model to the maze through a function-calling tool.
> The model reads each page and chooses a maze URL. Python validates and opens
> it, returns the result to the model, and records visits, repeats, links, and
> token usage. The loop continues until the model finds the exit or reaches a
> fixed limit. The notebook displays a room report each turn and a final map
> and run summary."

## Reading the notebook cells

Run `agent_tools.ipynb` from top to bottom. The last code cell now calls
`run_agent()`, so the notebook visibly prints progress, page calls, model
findings, and a final run summary. This makes live website and OpenRouter API
requests and may use API credits.

The notebook has 12 cells, in this order:

| Cells | What they do |
|---|---|
| 1 | Introduces the project and explains that running all cells starts exploration. |
| 2–3 | Load dependencies and configuration, then create the OpenRouter client. |
| 4–5 | Define the model's JSON tool schema and the exploration instructions. |
| 6–7 | Define and explain `open_webpage`, including URL validation. |
| 8–9 | Explain and define the model/tool loop, room-by-room displays, map, and final run statistics. |
| 10–11 | Explain and start the live maze run. |
| 12 | Summarizes the architecture and its current limitation. |

Additional notebook detail: `maze_agent.ipynb` has seven cells. Cells 0–1
install/check OpenAI and Requests, cells 2–3 fetch and display the homepage,
cell 4 defines `open_webpage`, cell 5 tests it, and cell 6 is blank.
`maze_map.ipynb` has zero cells.

## Simplified code walkthrough

In [`simple_maze_agent.py`](simple_maze_agent.py):

- `BASE_URL`, `MODEL`, and `MAX_CALLS` are the run settings.
- `TOOL` is the JSON contract the model must follow to request a page.
- `SYSTEM_PROMPT` tells the model how to explore and what not to invent.
- `open_webpage` checks the host and downloads the webpage with Requests.
- `run_agent` creates the OpenRouter client and initial conversation.
- The `while` loop requests a model response. If there is a tool call, it
  checks the URL, opens the page, and adds the result as a `tool` message.
- `calls` caps page fetches; `tokens` accumulates usage returned by the API.
- When the model stops requesting tools, or the cap is reached, the script ends.

The script requires the `openai`, `requests`, and `python-dotenv` packages and
an `OPENROUTER_API_KEY` value in the environment or a local `.env` file. Set
`MAZE_MODEL` to change the model. The script was run successfully against the
live maze; the verified results are recorded below.

## Verified run

I ran `simple_maze_agent.py` against the live maze. It reached Room 35 and
returned this secret message:

> Welcome to the start of the course! Prepare for 3 intensive weeks ahead.

The recorded page-call sequence was: homepage, then
`1 → 14 → 62 → 39 → 71 → 39 → 62 → 48 → 83 → 25 → 35`.
That is 12 successful webpage calls including the homepage, 11 room-page
visits, and 9 unique rooms. The model reported 29,998 total tokens across the
run. Room 71 was a dead end, and the run saw but did not explore branches 27
and 56. The exit and secret message match the saved report.

## What the saved report says

The saved report says the exit was Room 35, the secret message was “Welcome to
the start of the course! Prepare for 3 intensive weeks ahead,” and the route
including backtracking was `1 → 14 → 62 → 39 → 71 → 39 → 62 → 48 → 83 → 25 → 35`.
It lists nine unique rooms visited and two discovered but unexplored branches:
Rooms 27 and 56.

The saved report and live run give the same message and room sequence, but
their call counts differ. The notebook's saved report says 10 webpage calls
and 9 room-page visits, while the verified run made 12 calls including the
homepage and 11 room-page visits (with backtracking). The notebook also
corrects a reported `71 → 62` shortcut to the physically valid
`71 → 39 → 62`. Use the captured URL history for call counts, and keep
physical movement and webpage requests as separate metrics.

## Limitations and next improvements

- Keep `visited_rooms`, `room_connections`, `unexplored_exits`, and the current
  route in Python data structures. Do not rely only on model memory.
- Validate every requested URL against the exact maze domain and expected path.
- Handle tool errors and malformed model arguments with clear retry/stop rules.
- Build the report from captured run data rather than hard-coded route and
  secret-message values.
- Avoid duplicate dependency-install cells and repeated manual calls; install
  packages once from `requirements.txt`.
- The tool schema should ideally expose structured room/navigation actions or
  a narrower page identifier, rather than allowing an arbitrary URL string.
