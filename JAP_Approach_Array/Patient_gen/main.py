import random as rd
import os

class Patient:
    def __init__(self, dept, id, init_type):
        # varible declaration
        self.dept = dept
        self.id = id
        self.init_type = init_type

        if type == 1:
            self.op_time = self.rnd_time()
            self.lab_time = 0
            self.return_time = 0
        elif type == 2:
            self.op_time = self.rnd_time()
            self.lab_time = self.rnd_time(1)
            self.return_time = 0
        else:
            self.op_time = self.rnd_time()
            self.lab_time = self.rnd_time(1)
            self.return_time = int(self.op_time/2)

    def rnd_time(self, flag=0):
        if self.dept == "A":
            if flag > 0:
                return 30 + rd.randint(-5, 10)
            else:
                return 10 + rd.randint(-5, 5)
        else:
            if flag > 0:
                return 25 + rd.randint(-5, 10)
            else:
                return 15 + rd.randint(-5, 5)


if __name__ == '__main__':
    total_patient = 30
    patient_list = []

    # percent
    dept_percent = [0.5, 0.5]
    type_percent = [0.5, 0.3, 0.2]  # 1~50 51~80 81~100

    A_id = 1
    B_id = 1

    for i in range(0, total_patient):
        dept_rnd = rd.randint(0, 100)
        type_rnd = rd.randint(1, 100)
        if dept_rnd > (dept_percent[0] * 100):
            dept = "A"
            id = A_id
            A_id = A_id + 1
        else:
            dept = "B"
            id = B_id
            B_id = B_id + 1
        #print(str(type_rnd))

        if type_rnd <= (int(type_percent[0] * 100)):
            type = 1
        elif type_rnd <= (int(type_percent[0] * 100)) + (int(type_percent[1] * 100)):
            type = 2
        else:
            type = 3
        temp_patient = Patient(dept, id, type)
        patient_list.append(temp_patient)


    # write to file
    with(open(os.path.join('../', 'source.txt'), mode='w')) as f:
        f.write(str(total_patient) + " " + str(type_percent[0]) + " " + str(type_percent[1]) + " " + str(type_percent[2]) + "\n")
        for i in range(0, total_patient):
            f.write(patient_list[i].dept + ' ')
            f.write(str(patient_list[i].id) + ' ')
            f.write(str(patient_list[i].init_type) + ' ')
            f.write(str(patient_list[i].op_time) + ' ')
            f.write(str(patient_list[i].lab_time) + ' ')
            f.write(str(patient_list[i].return_time) + '\n')
        f.close()
