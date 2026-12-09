#!/usr/bin/env python3
"""
Script to split an iCalendar (.ics) file into two separate files:
- bdays.ics: Contains all entries with birthday-related keywords in the name
- personal.ics: Contains all other entries

Birthday keywords: "birthday", "geburtstag", "bday", "b-day", "b.day", "Geburstag"
All birthday events will be standardized to use "Geburtstag" and have 🎂 emoji added.
"""

import re
import sys
from ics import Calendar
from ics.event import Event


# Matches "birthday", "geburtstag", the typo "geburstag", "bday", "b-day" and "b.day" in any case
BIRTHDAY_PATTERN = re.compile(r"birthday|geburt?stag|b[-.]?day", re.IGNORECASE)


def is_birthday_event(event):
    """Check if an event is birthday-related based on its name."""
    if not isinstance(event, Event):
        return False
    return bool(event.name and BIRTHDAY_PATTERN.search(event.name))


def standardize_name(name):
    """Replace birthday keyword variants with "Geburtstag" and append a 🎂."""
    name = BIRTHDAY_PATTERN.sub("Geburtstag", name)
    if not name.endswith("🎂"):
        name += " 🎂"
    return name


def split_calendar(input_file, bdays_file, personal_file):
    """Split the input calendar into birthday and personal calendars."""
    # Read the input calendar
    with open(input_file, 'r', encoding='utf-8') as f:
        calendar = Calendar(f.read())
    
    # Create separate calendars for birthdays and personal events
    bdays_cal = Calendar()
    personal_cal = Calendar()
    
    # Iterate through all events and categorize them
    for event in calendar.events:
        if is_birthday_event(event):
            if event.name:
                event.name = standardize_name(event.name)
            bdays_cal.events.add(event)
        else:
            personal_cal.events.add(event)
    
    # Write the birthdays calendar
    with open(bdays_file, 'w', encoding='utf-8') as f:
        f.writelines(bdays_cal.serialize_iter())
    
    # Write the personal calendar
    with open(personal_file, 'w', encoding='utf-8') as f:
        f.writelines(personal_cal.serialize_iter())
    
    print(f"Successfully split calendar:")
    print(f"  - Birthdays: {bdays_file} ({len(bdays_cal.events)} events)")
    print(f"  - Personal: {personal_file} ({len(personal_cal.events)} events)")


def main():
    if len(sys.argv) != 2:
        print("Usage: python split_calendar.py <input.ics>")
        sys.exit(1)
    
    input_file = sys.argv[1]
    bdays_file = "bdays.ics"
    personal_file = "personal.ics"
    
    try:
        split_calendar(input_file, bdays_file, personal_file)
    except FileNotFoundError:
        print(f"Error: Input file '{input_file}' not found.")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()