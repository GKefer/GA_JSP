from patient import Patient

def read_file() -> (int, float, list[Patient], list[Patient]):
    with open('data/source.txt', mode='r') as file:
        first_line = file.readline().split()
        total_patient = int(first_line[0])
        type_percent = [float(first_line[0]), float(first_line[1]), float(first_line[2])]
        a_room = []
        b_room = []
        patient_list = []
        for i in range(total_patient):
            line = file.readline().split()
            department = line[0]
            id = int(line[1])
            type = int(line[2])
            op_time = int(line[3])
            lab_time = int(line[4])
            return_time = int(line[5])
            patient = Patient(department, id, type, op_time, lab_time, return_time)
            if department == 'A':
                a_room.append(patient)
            elif department == 'B':
                b_room.append(patient)
            else:
                raise ValueError("Invalid type")
            patient_list.append(patient)
    return total_patient, type_percent, a_room, b_room
