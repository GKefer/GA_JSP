import matplotlib.pyplot as plt
import os


def ensure_directory_exists(folder):
    if not os.path.exists(folder):
        os.makedirs(folder)


def calc_first_patient_time(patients: list):
    time = patients[0].start_op_time
    for patient in patients:
        if patient.start_op_time < time:
            time = patient.start_op_time
    return time


def save_department_data(patients, department_name):
    # Make sure the output directory exists
    ensure_directory_exists('data')
    # Filtering patients for the specific department
    department_patients = [p for p in patients if p.department == department_name]
    # Writing data to a file
    with open(f"data/result_{department_name}_data.txt", "w") as file:
        for patient in department_patients:
            file.write(
                f"Dept ID: {department_name}, Patient ID: {patient.id}, Start: {patient.start_op_time}, End: {patient.exit_op_time}\n")


def save_lab_data(a_patients, b_patients):
    # Make sure the output directory exists
    ensure_directory_exists('data')
    # Combine patients from A and B, then filter those who require lab based on their type
    lab_patients = [p for p in a_patients + b_patients if p.type >= 2]
    # Writing data to a file
    with open("data/result_LAB_data.txt", "w") as file:
        for patient in lab_patients:
            file.write(
                f"Dept ID: {patient.department}, Patient ID: {patient.id}, Start: {patient.start_lab_time}, End: {patient.exit_lab_time}\n")


def plot_patient_schedule(name: str, patients: list) -> None:
    fig, ax = plt.subplots(figsize=(20, 7))
    need_op_time_label = False
    need_lab_time_label = False
    need_return_time_label = False

    for patient in patients:
        if patient.op_time > 0:
            plt.plot([patient.start_op_time, patient.exit_op_time], [patient.id, patient.id], 'b-',
                     label='Op Time' if not need_op_time_label else "")
            need_op_time_label = True
        if patient.lab_time > 0:
            plt.plot([patient.start_lab_time, patient.exit_lab_time], [patient.id, patient.id], 'g-',
                     label='Lab Time' if not need_lab_time_label else "")
            need_lab_time_label = True
        if patient.return_time > 0:
            plt.plot([patient.start_return_time, patient.exit_return_time], [patient.id, patient.id], 'r-',
                     label='Return Time' if not need_return_time_label else "")
            need_return_time_label = True

    if need_op_time_label or need_lab_time_label or need_return_time_label:
        plt.legend()

    plt.xlabel('Time')
    plt.ylabel('Patient ID')
    plt.title(f'{name} Department Patient Schedule')
    plt.grid(True)

    start_time = calc_first_patient_time(patients)
    plt.xlim(start_time, max(patient.exit_op_time for patient in patients) + 10)
    plt.ylim(0, max(patient.id for patient in patients) + 1)
    plt.yticks(range(1, max(patient.id for patient in patients) + 1))

    # Make sure the output directory exists
    ensure_directory_exists('data')
    plt.savefig(f'data/result_{name}_schedule.png')
    plt.close(fig)
