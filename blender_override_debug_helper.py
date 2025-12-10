#!/usr/bin/env python3

import subprocess
import sys
import re
import time
import argparse

def run_blender(blender_executable_path, additional_args=None, purge_time=2):
    # Construct the command with additional arguments if provided
    command = [blender_executable_path]
    if additional_args:
        command.extend(additional_args)

    try:
        process = subprocess.Popen(
            command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
        )

        # Process output line by line
        for line in process.stdout:
            if re.search(r"\d{2}:\d{2}\.\d{3}\s+context\s+\|", line):
                # Perform processing on matching lines
                process_matching_line(line, purge_time=purge_time)
            else:
                # Print other lines to the console
                print(line, end="")

        process.wait()
        if process.returncode != 0:
            raise subprocess.CalledProcessError(process.returncode, command)

    except subprocess.CalledProcessError as e:
        print(f"An error occurred while running Blender: {e}", file=sys.stderr)
        sys.exit(1)

    # Report accessed context members at the end of the process
    report_accessed_context_members()

def process_matching_line(line, purge_time):
    # Track already processed file/line/member combinations with timestamps
    processed_entries = getattr(process_matching_line, "processed_entries", {})
    all_entries = getattr(process_matching_line, "all_entries", set())

    # Current time for timestamp comparison
    current_time = time.time()

    # Purge entries older than the specified purge time
    processed_entries = {
        entry: timestamp
        for entry, timestamp in processed_entries.items()
        if current_time - timestamp <= purge_time
    }

    # Extract and normalize the relevant parts of the line for de-duplication
    match = re.search(r"\|\s+(?P<file>[^:]+):(?P<line>\d+):\s*(?P<member>.+)", line)
    if match:
        file = match.group("file").strip()
        line_number = match.group("line").strip()
        member = match.group("member").strip()  # Full member name after the colon
        entry = (file, line_number, member)

        # Check if the entry is already processed
        if entry not in processed_entries:
            print(line, end="")
            processed_entries[entry] = current_time
            all_entries.add(entry)

    # Store the processed entries and all entries back to the function attributes
    process_matching_line.processed_entries = processed_entries
    process_matching_line.all_entries = all_entries

def report_accessed_context_members():
    all_entries = getattr(process_matching_line, "all_entries", set())

    print("\n==================== Report of Accessed Context Members ====================")
    if not all_entries:
        print("No context members were accessed.")
        print("=======================================================================")
        return

    # Group entries by file and line
    grouped_entries = {}
    for file, line_number, member in all_entries:
        key = (file, line_number)
        if key not in grouped_entries:
            grouped_entries[key] = []
        grouped_entries[key].append(member)

    for (file, line_number), members in grouped_entries.items():
        try:
            with open(file, "r") as f:
                lines = f.readlines()
                line_text = lines[int(line_number) - 1].strip() if int(line_number) <= len(lines) else None
        except Exception as e:
            line_text = None

        print(f"File: {file}, Line: {line_number}")
        if line_text:
            print(f"  Code: {line_text}")
        print("  Members:")
        for member in members:
            print(f"    - {member}")
        print("----------------------------------------------------------------------")

    print("=======================================================================")
    print("Note: If only UI elements (region, area, screen, window) were accessed, the operator may not depend on context and cannot be overridden.")

if __name__ == "__main__":
    # Parse command-line arguments
    parser = argparse.ArgumentParser(description="Run Blender with debug helper.")
    parser.add_argument("blender_executable_path", help="Path to the Blender executable.")
    parser.add_argument("additional_args", nargs=argparse.REMAINDER, help="Additional arguments to pass to Blender.")

    args = parser.parse_args()

    pruge_interval = 2  # Default purge interval in seconds
    
    run_blender(args.blender_executable_path, args.additional_args, purge_time=pruge_interval)