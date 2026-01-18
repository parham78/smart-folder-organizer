\# Smart Folder Organizer



A Python automation tool that watches a folder (like Downloads) and auto-sorts files into category folders.



\## Features

\- Watches a folder and moves new files into categorized folders

\- Configurable rules via `config.yaml`

\- Dry-run mode (no moves, just prints/logs)

\- Logs actions to `logs/organizer.log`



\## Run

```bash

python -m organizer.main --config config.yaml --dry-run

python -m organizer.main --config config.yaml --once

python -m organizer.main --config config.yaml



