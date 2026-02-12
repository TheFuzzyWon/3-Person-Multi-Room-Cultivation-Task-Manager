import pandas as pd
from datetime import date
import sys

def calculate_cycle_day(start_date, current_date):
    """
    Calculates the number of business days between start_date and current_date (inclusive).
    Mimics Excel's NETWORKDAYS function.
    """
    if pd.isna(start_date):
        return None
    # Generate business days range. bdate_range is inclusive of start and end.
    business_days = pd.bdate_range(start=start_date, end=current_date)
    return len(business_days)

def main():
    try:
        # Load data
        setup_df = pd.read_csv("templates/setup.csv")
        lifecycle_df = pd.read_csv("templates/lifecycle_tasks.csv")
        room_tasks_df = pd.read_csv("templates/room_tasks.csv")

        # Get today's date and day of week
        if len(sys.argv) > 1:
            today = pd.Timestamp(sys.argv[1])
        else:
            today = pd.Timestamp(date.today())

        day_of_week = today.day_name()

        print(f"Generating tasks for: {today.date()} ({day_of_week})")
        print("-" * 60)

        tasks = []

        # 1. Process Lifecycle Tasks
        # Filter active groups (where Start Date is not empty)
        active_groups = setup_df[setup_df['Start Date'].notna()].copy()

        for _, group in active_groups.iterrows():
            start_date = pd.to_datetime(group['Start Date'])

            # Calculate current cycle day
            cycle_day = calculate_cycle_day(start_date, today)

            if cycle_day is not None and cycle_day > 0:
                # Find tasks for this day
                todays_lifecycle_tasks = lifecycle_df[lifecycle_df['Day #'] == cycle_day]

                for _, task in todays_lifecycle_tasks.iterrows():
                    tasks.append({
                        'Source': 'Lifecycle',
                        'Group/Room': group['Group Name'],
                        'Task': task['Task Name'],
                        'Est Hours': task['Est Hours'],
                        'Assigned To': ''
                    })

        # 2. Process Room Tasks
        # Filter by day of week
        todays_room_tasks = room_tasks_df[room_tasks_df['Day of Week'] == day_of_week]

        for _, task in todays_room_tasks.iterrows():
            tasks.append({
                'Source': 'Room',
                'Group/Room': task['Room Name'],
                'Task': task['Task Name'],
                'Est Hours': task['Est Hours'],
                'Assigned To': ''
            })

        # 3. Output Results
        if tasks:
            result_df = pd.DataFrame(tasks)
            # Reorder columns to match the dashboard view
            result_df = result_df[['Source', 'Group/Room', 'Task', 'Est Hours', 'Assigned To']]
            print(result_df.to_string(index=False))

            # Calculate total hours
            total_hours = pd.to_numeric(result_df['Est Hours'], errors='coerce').sum()
            print("-" * 60)
            print(f"Total Est Hours: {total_hours}")
        else:
            print("No tasks found for today.")

    except FileNotFoundError as e:
        print(f"Error: Could not find template files. Make sure 'templates/' directory exists and contains CSV files.\n{e}")
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
