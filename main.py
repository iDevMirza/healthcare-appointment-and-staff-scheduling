import csv
from datetime import datetime


# Convert time into minutes
def to_minutes(value):

    t = datetime.strptime(value, "%I:%M %p")
    minutes = t.hour * 60 + t.minute

    return minutes


# Convert minutes into AM/PM time
def to_time(minutes):

    hour = minutes // 60
    minute = minutes % 60

    period = "AM"

    if hour >= 12:
        period = "PM"

    if hour > 12:
        hour = hour - 12

    if hour == 0:
        hour = 12

    return "%02d:%02d %s" % (hour, minute, period)


# Read CSV file
def read_csv(filename):

    data = []

    with open(filename, "r") as file:

        reader = csv.DictReader(file)

        for row in reader:
            data.append(row)

    return data


# ----------------------------------------
# Dynamic Programming for Staff Scheduling
# ----------------------------------------

def dynamic_programming(staff):

    requirements = []

    # Create coverage requirements
    for hour in range(9, 12):

        requirements.append(["Doctor", hour * 60])
        requirements.append(["Nurse", hour * 60])

    total_states = 2 ** len(requirements)

    target = total_states - 1

    dp = []
    selected = []

    # Initialise DP states
    for i in range(total_states):

        dp.append(float("inf"))
        selected.append([])

    dp[0] = 0

    # Check each staff member
    for person in staff:

        mask = 0

        start = to_minutes(person["start_time"])
        end = to_minutes(person["end_time"])
        cost = int(person["cost"])

        # Calculate coverage bitmask
        for i in range(len(requirements)):

            role = requirements[i][0]
            shift_start = requirements[i][1]
            shift_end = shift_start + 60

            if person["role"] == role:

                if start <= shift_start and end >= shift_end:

                    mask = mask | (1 << i)

        new_dp = dp.copy()
        new_selected = selected.copy()

        # Check previous DP states
        for state in range(total_states):

            if dp[state] != float("inf"):

                new_state = state | mask
                new_cost = dp[state] + cost

                # Keep the minimum-cost solution
                if new_cost < new_dp[new_state]:

                    new_dp[new_state] = new_cost

                    staff_group = selected[state].copy()

                    staff_group.append(person)

                    new_selected[new_state] = staff_group

        dp = new_dp
        selected = new_selected

    # Check whether full coverage is possible
    if dp[target] == float("inf"):

        return [], None

    return selected[target], dp[target]


# ----------------------------------------
# Generate Appointment Slots
# ----------------------------------------

def generate_slots():

    slots = []

    start = to_minutes("09:00 AM")
    end = to_minutes("12:00 PM")

    current_time = start

    while current_time < end:

        slots.append(current_time)

        current_time = current_time + 15

    return slots


# ----------------------------------------
# Sort Patients by Priority
# ----------------------------------------

def sort_patients(patients):

    high_priority = []
    medium_priority = []
    low_priority = []

    for patient in patients:

        if patient["priority"] == "High":

            high_priority.append(patient)

        elif patient["priority"] == "Medium":

            medium_priority.append(patient)

        else:

            low_priority.append(patient)

    # Sort each group by preferred time
    high_priority.sort(key=get_preferred_time)
    medium_priority.sort(key=get_preferred_time)
    low_priority.sort(key=get_preferred_time)

    sorted_patients = []

    for patient in high_priority:
        sorted_patients.append(patient)

    for patient in medium_priority:
        sorted_patients.append(patient)

    for patient in low_priority:
        sorted_patients.append(patient)

    return sorted_patients


def get_preferred_time(patient):

    return to_minutes(patient["preferred_time"])


# ----------------------------------------
# Greedy Algorithm for Patient Scheduling
# ----------------------------------------

def greedy_algorithm(patients, staff, slots):

    patients = sort_patients(patients)

    appointments = []
    unscheduled = []
    booked_slots = []

    clinic_end = to_minutes("12:00 PM")

    # Check each patient
    for patient in patients:

        preferred_time = to_minutes(
            patient["preferred_time"]
        )

        duration = int(patient["duration"])

        found = False

        if duration <= 0 or duration % 15 != 0:

            raise ValueError("Invalid appointment duration")

        # Search available appointment slots
        for start in slots:

            end = start + duration

            if start < preferred_time:
                continue

            if end > clinic_end:
                continue

            available = True

            # Check whether slots are booked
            for slot in range(start, end, 15):

                if slot in booked_slots:

                    available = False
                    break

            if available == False:
                continue

            doctor = None
            nurse = None

            # Check staff availability
            for person in staff:

                staff_start = to_minutes(
                    person["start_time"]
                )

                staff_end = to_minutes(
                    person["end_time"]
                )

                if staff_start <= start and staff_end >= end:

                    if person["role"] == "Doctor":

                        doctor = person["staff_id"]

                    elif person["role"] == "Nurse":

                        nurse = person["staff_id"]

            # Schedule patient if both staff are available
            if doctor != None and nurse != None:

                appointment = {
                    "patient_id": patient["patient_id"],
                    "priority": patient["priority"],
                    "start": start,
                    "end": end,
                    "doctor": doctor,
                    "nurse": nurse,
                    "waiting_time": start - preferred_time
                }

                appointments.append(appointment)

                # Reserve appointment slots
                for slot in range(start, end, 15):

                    booked_slots.append(slot)

                found = True

                break

        # Store unscheduled patient
        if found == False:

            unscheduled.append(patient)

    return appointments, unscheduled


# ----------------------------------------
# Calculate Staff Coverage
# ----------------------------------------

def calculate_coverage(staff):

    total_requirements = 6
    covered = 0

    for hour in range(9, 12):

        shift_start = hour * 60
        shift_end = shift_start + 60

        doctor_available = False
        nurse_available = False

        for person in staff:

            start = to_minutes(person["start_time"])
            end = to_minutes(person["end_time"])

            if start <= shift_start and end >= shift_end:

                if person["role"] == "Doctor":

                    doctor_available = True

                elif person["role"] == "Nurse":

                    nurse_available = True

        if doctor_available == True:
            covered = covered + 1

        if nurse_available == True:
            covered = covered + 1

    coverage = (covered / total_requirements) * 100

    return coverage


# ----------------------------------------
# Performance Metrics
# ----------------------------------------

def calculate_metrics(patients, appointments, staff, cost):

    total_patients = len(patients)
    scheduled_patients = len(appointments)

    unscheduled_patients = (
        total_patients - scheduled_patients
    )

    total_waiting_time = 0
    conflicts = 0

    # Calculate total waiting time
    for appointment in appointments:

        total_waiting_time = (
            total_waiting_time
            + appointment["waiting_time"]
        )

    # Calculate average waiting time
    average_waiting = None

    if scheduled_patients > 0:

        average_waiting = (
            total_waiting_time / scheduled_patients
        )

    # Calculate allocation rate
    allocation_rate = 0

    if total_patients > 0:

        allocation_rate = (
            scheduled_patients / total_patients
        ) * 100

    # Calculate staff coverage
    coverage = calculate_coverage(staff)

    # Check appointment conflicts
    for i in range(len(appointments)):

        for j in range(i + 1, len(appointments)):

            first = appointments[i]
            second = appointments[j]

            if first["start"] < second["end"]:

                if second["start"] < first["end"]:

                    conflicts = conflicts + 1

    print("\nPERFORMANCE METRICS")
    print("----------------------------------------")

    print("Total patients:", total_patients)
    print("Scheduled patients:", scheduled_patients)
    print("Unscheduled patients:", unscheduled_patients)
    print("Staff cost: £", cost)
    print("Staff coverage:", coverage, "%")

    if average_waiting != None:

        print("Average waiting time:",
              round(average_waiting, 2), "minutes")

    else:

        print("Average waiting time: N/A")

    print("Allocation rate:", allocation_rate, "%")
    print("Appointment conflicts:", conflicts)


# Get appointment start time
def get_start_time(appointment):

    return appointment["start"]


# ----------------------------------------
# Main Program
# ----------------------------------------

staff = read_csv("./data/staffs.csv")
patients = read_csv("./data/patients.csv")


# Step 1: Staff Scheduling
selected_staff, cost = dynamic_programming(staff)


if cost == None:

    print("Required staff coverage is not possible.")

else:

    print("STAFF SCHEDULE - DYNAMIC PROGRAMMING")
    print("--------------------------------------------------")

    for person in selected_staff:

        print(
            person["staff_id"],
            person["role"],
            person["start_time"],
            "-",
            person["end_time"],
            "£" + person["cost"]
        )

    print("\nMinimum staff cost: £", cost)


    # Step 2: Generate appointment slots
    slots = generate_slots()


    # Step 3: Patient Scheduling
    appointments, unscheduled = greedy_algorithm(
        patients,
        selected_staff,
        slots
    )


    # Sort appointments by start time
    appointments.sort(key=get_start_time)

    print("\nPATIENT SCHEDULE - GREEDY ALGORITHM")
    print("--------------------------------------------------")

    for appointment in appointments:

        print(
            appointment["patient_id"],
            appointment["priority"],
            to_time(appointment["start"]),
            "-",
            to_time(appointment["end"]),
            "Doctor:", appointment["doctor"],
            "Nurse:", appointment["nurse"]
        )


    # Step 4: Display unscheduled patients
    print("\nUNSCHEDULED PATIENTS")
    print("--------------------------------------------------")

    if len(unscheduled) == 0:

        print("All patients are scheduled.")

    else:

        for patient in unscheduled:

            print(
                patient["patient_id"],
                patient["priority"]
            )


    # Step 5: Calculate performance
    calculate_metrics(
        patients,
        appointments,
        selected_staff,
        cost
    )