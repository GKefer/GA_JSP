import os.path

from GA import GA_JSP
from draw import plot_patient_schedule
from draw import save_department_data, save_lab_data
from readfile import read_file
import time

if __name__ == '__main__':
    patient_count, type_percent, A_room, B_room = read_file()
    jsp = GA_JSP(patient_count, type_percent, A_room, B_room, 4, 1024, 2, 0.05, 0.1)
    print("GA Processing...")
    start_compute_time = time.localtime()

    if os.path.exists('./fitness_log.txt'):
        os.remove('./fitness_log.txt')
    start_time = time.perf_counter()
    plot_patient_schedule('A_org', jsp.a_room)
    plot_patient_schedule('B_org', jsp.b_room)

    a_room, b_room = jsp.generation()
    plot_patient_schedule('A_cro', a_room)
    plot_patient_schedule('B_cro', b_room)

    save_department_data(jsp.a_room, 'A')
    save_department_data(jsp.b_room, 'B')

    save_lab_data(jsp.a_room, jsp.b_room)

    end_time = time.perf_counter()

    print("All_time_fitness", jsp.calc_all_time_fitness(a_room, b_room))
    print("Rule_illegal_fitness", jsp.calc_rule_illegal_fitness(b_room, a_room))
    print("Start Time: ", time.strftime("%Y-%m-%d %H:%M:%S", start_compute_time))
    print("End Time: ", time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()))
    print("Duration Time: ", end_time - start_time)
    # print(a_room[0].start_op_time, " ", a_room[0].exit_op_time)
