# ICS to Markdown Converter

Convert Google Calendar ICS exports into readable monthly markdown files.

## Features

- Parses ICS (iCalendar) files from Google Calendar
- Organizes events by year-month into separate files (YYYY-MM.md)
- Groups events chronologically by date within each month
- Displays event details including:
  - Time and title
  - Attendees (excluding meeting rooms)
  - Event descriptions
- Automatically removes Google Meet auto-generated sections
- Handles timezone conversion to Australia/Melbourne
- Supports both timed events and all-day events
- Cleans up HTML formatting in descriptions

## Installation

1. Create a virtual environment and install dependencies:

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

```bash
# Basic usage (creates output/ directory)
python ics2md.py your-calendar.ics

# Specify custom output directory
python ics2md.py your-calendar.ics my-output-dir
```

## Output Format

The converter creates monthly text files with this structure:

```
# 2021-07

## Thursday, July 01, 2021

### 9:30 AM - 10:00 AM: Team Standup

**Attendees:** John Smith, Jane Doe

Meeting notes here...

### 2:00 PM - 3:00 PM: Project Review

**Attendees:** Bob Johnson

Project discussion details...

## Friday, July 02, 2021

### All day: Conference

Conference details...
```

## Example

Export your Google Calendar as an ICS file, then run:

```bash
python ics2md.py calendar.ics
```

This will create files like:
- `output/2021-07.md`
- `output/2021-08.md`
- `output/2022-01.md`
- etc.

Each file contains all events for that month, organized chronologically.

## Requirements

- Python 3.7+
- icalendar >= 5.0.0
- pytz >= 2021.1

## License

MIT License

Copyright (c) 2025

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
