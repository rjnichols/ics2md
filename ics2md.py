#!/usr/bin/env python3
"""
ICS to Markdown Converter
Converts Google Calendar ICS exports to monthly markdown files (YYYY-MM.md)
"""

import os
import sys
from datetime import datetime
from collections import defaultdict
from icalendar import Calendar
import pytz


def parse_datetime(dt, default_tz=None):
    """Parse datetime from ICS format and convert to local timezone"""
    if dt is None:
        return None

    # Handle date-only values (all-day events)
    if isinstance(dt, datetime):
        if dt.tzinfo is None and default_tz:
            dt = default_tz.localize(dt)
        elif dt.tzinfo is None:
            # Assume UTC if no timezone
            dt = pytz.UTC.localize(dt)
        return dt
    else:
        # It's a date object (all-day event)
        return dt


def format_time(dt):
    """Format datetime for display"""
    if isinstance(dt, datetime):
        return dt.strftime("%I:%M %p").lstrip("0")
    else:
        # All-day event
        return "All day"


def format_date(dt):
    """Format date for display"""
    if isinstance(dt, datetime):
        return dt.strftime("%A, %B %d, %Y")
    else:
        return dt.strftime("%A, %B %d, %Y")


def get_month_key(dt):
    """Get YYYY-MM key for grouping"""
    if isinstance(dt, datetime):
        return dt.strftime("%Y-%m")
    else:
        return dt.strftime("%Y-%m")


def get_day_key(dt):
    """Get date for grouping by day"""
    if isinstance(dt, datetime):
        return dt.date()
    else:
        return dt


def clean_description(desc):
    """Clean up description text"""
    if not desc:
        return ""

    # Remove Google Meet auto-generated sections
    lines = desc.split('\n')
    cleaned_lines = []
    in_meet_section = False

    for line in lines:
        # Detect start/end of Google Meet section marker (may be truncated)
        # The marker is a long string of -::~:~ repeated many times
        if line.startswith('-::~:~::~:~:~:~:~:~:~:~:~:~:~:~:~:~:~:~:~'):
            in_meet_section = not in_meet_section
            continue

        # Skip lines inside the Meet section
        if in_meet_section:
            continue

        cleaned_lines.append(line)

    result = '\n'.join(cleaned_lines).strip()

    # Also clean up HTML line breaks and tags if present
    result = result.replace('<br>', '\n').replace('<br/>', '\n').replace('<br />', '\n')

    return result if result else None


def extract_attendees(event):
    """Extract attendee names from event"""
    attendees = []

    if 'ATTENDEE' in event:
        attendee_list = event['ATTENDEE']
        if not isinstance(attendee_list, list):
            attendee_list = [attendee_list]

        for attendee in attendee_list:
            # Get CN (Common Name) parameter
            cn = attendee.params.get('CN', '')
            # Skip resources (meeting rooms)
            cutype = attendee.params.get('CUTYPE', '')
            if cutype == 'RESOURCE':
                continue
            if cn:
                attendees.append(cn)

    return attendees


def convert_ics_to_markdown(ics_path, output_dir='output'):
    """Convert ICS file to monthly markdown files"""

    # Create output directory
    os.makedirs(output_dir, exist_ok=True)

    # Read and parse ICS file
    with open(ics_path, 'rb') as f:
        cal = Calendar.from_ical(f.read())

    # Get timezone from calendar
    default_tz = pytz.timezone('Australia/Melbourne')

    # Group events by month
    events_by_month = defaultdict(list)

    # Extract all events
    for component in cal.walk():
        if component.name == "VEVENT":
            dtstart = component.get('DTSTART')
            if dtstart is None:
                continue

            dt = parse_datetime(dtstart.dt, default_tz)

            # Convert to Melbourne time if it's a datetime
            if isinstance(dt, datetime) and dt.tzinfo:
                dt = dt.astimezone(default_tz)

            dtend = component.get('DTEND')
            end_dt = parse_datetime(dtend.dt if dtend else None, default_tz)
            if isinstance(end_dt, datetime) and end_dt.tzinfo:
                end_dt = end_dt.astimezone(default_tz)

            summary = str(component.get('SUMMARY', 'Untitled'))
            description = clean_description(str(component.get('DESCRIPTION', '')))
            attendees = extract_attendees(component)

            month_key = get_month_key(dt)

            events_by_month[month_key].append({
                'start': dt,
                'end': end_dt,
                'summary': summary,
                'description': description,
                'attendees': attendees,
            })

    # Generate markdown files for each month
    for month_key in sorted(events_by_month.keys()):
        events = events_by_month[month_key]

        # Sort events by start time
        # Normalize dates to datetime for sorting (all-day events go first)
        def sort_key(e):
            day = get_day_key(e['start'])
            if isinstance(e['start'], datetime):
                return (day, e['start'])
            else:
                # All-day events: use midnight
                return (day, datetime.combine(day, datetime.min.time()).replace(tzinfo=pytz.UTC))
        events.sort(key=sort_key)

        # Group by day
        events_by_day = defaultdict(list)
        for event in events:
            day_key = get_day_key(event['start'])
            events_by_day[day_key].append(event)

        # Generate markdown content
        lines = [f"# {month_key}\n"]

        for day_key in sorted(events_by_day.keys()):
            day_events = events_by_day[day_key]

            # Use first event's start to format the date header
            first_event = day_events[0]
            lines.append(f"\n## {format_date(first_event['start'])}\n")

            for event in day_events:
                # Time and title
                time_str = format_time(event['start'])
                if event['end']:
                    end_time_str = format_time(event['end'])
                    if time_str != end_time_str:
                        time_str = f"{time_str} - {end_time_str}"

                lines.append(f"### {time_str}: {event['summary']}\n")

                # Attendees
                if event['attendees']:
                    lines.append(f"**Attendees:** {', '.join(event['attendees'])}\n")

                # Description
                if event['description']:
                    lines.append(f"\n{event['description']}\n")

                lines.append("")  # Blank line between events

        # Write to file
        output_path = os.path.join(output_dir, f"{month_key}.md")
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))

        print(f"Created: {output_path} ({len(events)} events)")

    print(f"\nConversion complete! Files written to: {output_dir}/")


def main():
    if len(sys.argv) < 2:
        print("Usage: python ics2md.py <ics_file> [output_dir]")
        sys.exit(1)

    ics_path = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else 'output'

    if not os.path.exists(ics_path):
        print(f"Error: File not found: {ics_path}")
        sys.exit(1)

    convert_ics_to_markdown(ics_path, output_dir)


if __name__ == '__main__':
    main()
