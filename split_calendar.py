#!/usr/bin/env python3
"""
Script to split an iCalendar (.ics) file into two separate files:
- bdays.ics: Contains all entries with birthday-related keywords in the name
- personal.ics: Contains all other entries

Birthday keywords: "birthday", "geburtstag", "bday", "b-day", "b.day", "Geburstag"
All birthday events will be standardized to use "Geburtstag" and have 🎂 emoji added.
"""

import sys
from ics import Calendar
from ics.event import Event


def is_birthday_event(event):
    """Check if an event is birthday-related based on its name."""
    if not isinstance(event, Event):
        return False
    
    name = event.name.lower() if event.name else ""
    birthday_keywords = ["birthday", "geburtstag", "bday", "b-day", "b.day", "Geburstag"]
    
    return any(keyword.lower() in name.lower() for keyword in birthday_keywords)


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
            # Standardize the event name to use "Geburtstag"
            if event.name:
                name_lower = event.name.lower()
                # Replace all birthday keyword variations with "Geburtstag"
                standardized_name = event.name
                if "birthday" in name_lower:
                    standardized_name = standardized_name.replace("birthday", "Geburtstag").replace("Birthday", "Geburtstag")
                if "geburtstag" in name_lower:
                    standardized_name = standardized_name.replace("geburtstag", "Geburtstag").replace("Geburtstag", "Geburtstag")
                if "bday" in name_lower:
                    standardized_name = standardized_name.replace("bday", "Geburtstag").replace("Bday", "Geburtstag").replace("BDAY", "Geburtstag")
                if "b-day" in name_lower:
                    standardized_name = standardized_name.replace("b-day", "Geburtstag").replace("B-Day", "Geburtstag").replace("B-DAY", "Geburtstag")
                if "b.day" in name_lower:
                    standardized_name = standardized_name.replace("b.day", "Geburtstag").replace("B.Day", "Geburtstag").replace("B.DAY", "Geburtstag")
                if "geburstag" in name_lower:
                    standardized_name = standardized_name.replace("Geburstag", "Geburtstag")
                
                event.name = standardized_name
                
                # Add birthday emoji to the event name
                if not event.name.endswith('🎂'):
                    event.name += ' 🎂'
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