# Simple 1:1 Meetup Organizer

This is a lightweight command-line app for organizing 1 on 1 meetups in a group.

## What it does

- Stores a list of people.
- Suggests meetup pairs.
- Prefers pairs who have not met recently.
- Supports odd group sizes (one person can be unpaired each round).
- Saves meetup history with dates.

## Run

From the `MeetupOrganizer` folder:

```powershell
python simple_meetup_app.py
```

## Data storage

The app saves data in:

- `meetup_data.json`

That file is created automatically after your first change/save action.
