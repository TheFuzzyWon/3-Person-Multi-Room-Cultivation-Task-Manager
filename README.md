1. GOOGLE_SHEETS_INSTRUCTIONS.md (The Main Guide)
This file contains the formulas and step-by-step setup.

# Google Sheets Cultivation Manager Guide

This guide explains how to build a Google Sheet to manage your 3-person team, 5-room rotation, and 14-day staggered cycles.

## 1. Sheet Structure (The Tabs)

You will need to create **4 Tabs** in your Google Sheet:
1.  **Setup**: Where you define your current active groups and rooms.
2.  **Lifecycle_Tasks**: The master list of tasks based on plant age (Day 1 to Harvest).
3.  **Room_Tasks**: Recurring maintenance tasks (e.g., "Clean Filters every Monday").
4.  **Dashboard**: The daily view for your team.

---

## 2. Tab Breakdown & Columns

### Tab 1: `Setup`
This is your control panel. Enter data here, and the Dashboard will update automatically.

| Column | Header | Description | Example Data |
| :--- | :--- | :--- | :--- |
| **A** | **Group Name** | Name of the harvest group | `Harvest Group A` |
| **B** | **Start Date** | Date the cycle began (Day 1) | `10/02/2023` |
| **C** | **Current Room** | Where they are now | `Flower 1` |
| **D** | **Current Cycle Day** | **Formula** (see below) | `45` |

**Formula for Cell D2 (Copy down):**
```excel
=IF(ISBLANK(B2), "", NETWORKDAYS(B2, TODAY()))
Note: NETWORKDAYS automatically excludes weekends, so Day 1 is Monday, Day 5 is Friday, Day 6 is next Monday.

Tab 2: Lifecycle_Tasks
Your master recipe. List every task required from start to finish.

Column	Header	Example Data
A	Day #	1
B	Stage	Clone
C	Task Name	Cut Clones
D	Est Hours	4
Day 1 = First Monday. Day 6 = Second Monday.
Tab 3: Room_Tasks
Tasks that happen on specific days of the week, regardless of plant age.

Column	Header	Example Data
A	Room Name	Flower 1
B	Day of Week	Monday
C	Task Name	Clean Filters
D	Est Hours	1
Days: Monday, Tuesday, Wednesday, Thursday, Friday.
Tab 4: Dashboard (The Daily Generator)
This is where the magic happens.

Top Section:

Cell B1: Date:
Cell C1: =TODAY() (or manually type a date to plan ahead)
Cell B2: Day of Week:
Cell C2: =TEXT(C1, "dddd")
Task List Section (The Generator): Create a header row (Row 5): Source | Group/Room | Task | Est Hours | Assigned To

The Master Formula (Cell A6): Paste this into cell A6. This formula dynamically pulls tasks for all active groups based on their start date and adds the recurring room tasks.

=LET(
  today_date, $C$1,
  day_of_week, $C$2,
  active_groups, FILTER(Setup!$A$2:$A$20, Setup!$A$2:$A$20 <> ""),
  
  // 1. Get Lifecycle Tasks for all active groups
  lifecycle_data, REDUCE({"Source", "Group", "Task", "Hours"}, active_groups, LAMBDA(acc, group_name, 
    LET(
      start_date, VLOOKUP(group_name, Setup!$A:$B, 2, FALSE),
      current_day, NETWORKDAYS(start_date, today_date),
      tasks, FILTER(Lifecycle_Tasks!$C:$D, Lifecycle_Tasks!$A:$A = current_day, "No Tasks"),
      is_empty, (INDEX(tasks, 1, 1) = "No Tasks"),
      new_rows, IF(is_empty, {"", "", "", ""}, HSTACK(IF(SEQUENCE(ROWS(tasks)), "Lifecycle"), IF(SEQUENCE(ROWS(tasks)), group_name), tasks)),
      IF(is_empty, acc, VSTACK(acc, new_rows))
    )
  )),

  // 2. Get Room Tasks for today
  room_tasks_filtered, FILTER(Room_Tasks!$A:$D, Room_Tasks!$B:$B = day_of_week, "No Tasks"),
  room_data, IF(INDEX(room_tasks_filtered, 1, 1) = "No Tasks", {"", "", "", ""}, 
    HSTACK(IF(SEQUENCE(ROWS(room_tasks_filtered)), "Room"), INDEX(room_tasks_filtered, 0, 1), INDEX(room_tasks_filtered, 0, 3), INDEX(room_tasks_filtered, 0, 4))
  ),
  
  // 3. Combine them (Filtering out empty rows from placeholders)
  final_stack, VSTACK(lifecycle_data, room_data),
  FILTER(final_stack, INDEX(final_stack, 0, 3) <> "")
)
Workload Balancing (Side Panel): Create a small table to see who is overloaded.

Staff	Assigned Hours
Member A	=SUMIF(E:E, "Member A", D:D)
Member B	=SUMIF(E:E, "Member B", D:D)
Member C	=SUMIF(E:E, "Member C", D:D)
Total	=SUM(D:D)
Column E (Assigned To) in the main list should be a Dropdown with your 3 staff names.
As you select names for each task, the "Assigned Hours" table will update instantly.
3. Workflow
Monday Morning: Open the Dashboard.
Check the Total Hours. If it's 24 hours, everyone works 8 hours.
Go down the list and assign names in Column E.
Watch the "Assigned Hours" table to keep things even.
Print the sheet or share it with the team.

### 2. `templates/setup.csv` (Sample Setup Data)
Copy this into your **Setup** tab.

```csv
Group Name,Start Date,Current Room,Current Cycle Day,Notes
Harvest Group A,2023-10-02,Flower 1,,Check runoff daily
Harvest Group B,2023-10-16,Flower 2,,
Harvest Group C,2023-10-30,Veg,,
Harvest Group D,2023-11-13,Clone,,
Harvest Group E,,,
3. templates/lifecycle_tasks.csv (Sample Lifecycle Tasks)
Copy this into your Lifecycle_Tasks tab.

Day #,Stage,Task Name,Est Hours,Notes
1,Clone,Cut Clones,4,Take 100 cuttings
2,Clone,Check Humidity,0.5,Keep dome closed
5,Clone,Check Roots,0.5,Look for white tips
10,Clone,Transplant to 1gal,6,Use mycorrhizae
11,Veg,Water 1gal Pots,1,Check run-off
15,Veg,Top Plants,3,Remove apical meristem
29,Flower,Move to Flower Room,4,Install trellis
30,Flower,Defoliate Week 1,8,Strip bottom 1/3
50,Flower,Defoliate Week 3,8,Full strip
60,Flower,Flush,1,Plain water only
70,Harvest,Chop Plants,12,Hang whole plant
4. templates/room_tasks.csv (Sample Room Tasks)
Copy this into your Room_Tasks tab.

Room Name,Day of Week,Task Name,Est Hours,Notes
Flower 1,Monday,Check pH,0.5,Drift is normal
Flower 1,Monday,Clean Reservoirs,1,Scrub walls
Flower 2,Tuesday,Check pH,0.5,
Flower 2,Tuesday,Clean Reservoirs,1,
Veg,Wednesday,IPM Spray,2,Wear PPE
Clone,Monday,Change Dome Water,0.5,Warm water
Dry A,Friday,Check Humidity,0.25,Goal 60%
