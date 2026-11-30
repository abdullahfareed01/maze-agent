# Autonomous Maze Exploration Agent

An AI agent explores the maze at <https://maze.edwarddonner.com/> using an
OpenRouter chat model and a Python webpage tool. The model chooses each door;
Python validates and opens the requested maze page, then returns its contents
to the model.

## Run the notebook

1. Install Python 3.10 or later.
2. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Install dependencies and create your local key file:

   ```powershell
   pip install -r requirements.txt
   Copy-Item .env.example .env
   ```

4. Put your OpenRouter key in `.env` as `OPENROUTER_API_KEY=...`.
5. Open `agent_tools.ipynb` in Jupyter or VS Code and choose the virtual
   environment kernel. Run all cells from top to bottom.

The last cell starts the live exploration. The notebook displays each room,
the visit path and observed map, then a final Markdown report with repeated
rooms, page-call and token counts, and the model's final answer. Live runs use
OpenRouter API credits.

To run the same agent from a terminal instead, use:

```powershell
python simple_maze_agent.py
```

## Project files

- `agent_tools.ipynb`: explained agent, tool schema, exploration loop, and
  Markdown run report.
- `simple_maze_agent.py`: compact terminal version of the tool-calling loop.
- `MAZE_AGENT_GUIDE.md`: notebook walkthrough and mentor-friendly explanation.
- `output/final_maze_report.md`: verified results from a live run.
- `output/maze_map.png`: map of the discovered maze connections.
- `.env.example`: environment-variable template. Keep `.env` private.

## Architecture

```text
Prompt and conversation → model chooses a maze URL → Python fetches page
         ↑                                               ↓
         └────────── page result added as tool message ──┘
```

The loop ends when the model stops requesting the webpage tool or reaches the
fixed call limit. Python records visits, repeated rooms, discovered links, and
token usage; it does not choose which door to explore.
