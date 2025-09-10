import copy
import numpy as np
import os
import random as rd
from patient import Patient
import sys
sys.setrecursionlimit(65535)

def calc_latest_time(a_room, b_room):
    """Calculate the latest time used in both rooms"""
    latest_times = [p.exit_op_time for p in a_room + b_room if p.exit_op_time > 0]
    if not latest_times:
        return 0
    return max(latest_times)


def patient_collect(a_room, b_room):
    """
    To collect all the patients in waiting rooms
    :param a_room:
    :param b_room:
    :return patients:
    """
    patients = []
    for i in range(len(a_room)):
        patients.append(a_room[i])
    for i in range(len(b_room)):
        patients.append(b_room[i])
    return patients


def calc_patient_fitness():
    return 0


def log_fitness(all_time_fitness, rule_illegal_fitness):
    with (open(os.path.join('./', 'fitness_log.txt'), mode='a')) as f:
        f.write(str(all_time_fitness) + ' ' + str(rule_illegal_fitness) + '\n')
        f.close()


class GA_JSP:
    def __init__(self, patient_count: int, type_percent: float, a_room: list[Patient], b_room: list[Patient],
                 generations: int, populations: int, crossover_times: int, mutate_percent: float,
                 elite_percent: float):
        # rd.seed(8964)
        self.patient_count: int = patient_count
        self.type_percent: float = type_percent
        self.a_room: list[Patient] = a_room
        self.b_room: list[Patient] = b_room
        self.generations: int = generations
        self.populations: int = populations
        self.crossover_times: int = crossover_times
        self.mutate_percent: float = mutate_percent
        self.elite_percent: float = elite_percent

        self.population_ndarray = self.init_population()

    def calc_max_time(self) -> int:
        """
        Calculates the maximum time of the whole population
        :return max(a_total_op_time, b_total_op_time, lab_total_time):
        """
        a_total_op_time: int = 0
        b_total_op_time: int = 0
        lab_total_time: int = 0
        for patient in self.a_room:
            a_total_op_time = a_total_op_time + patient.op_time + patient.return_time
            lab_total_time = lab_total_time + patient.lab_time
        for patient in self.b_room:
            b_total_op_time = b_total_op_time + patient.op_time + patient.return_time
            lab_total_time = lab_total_time + patient.lab_time
        return max(a_total_op_time, b_total_op_time, lab_total_time)

    def fill_op_rooms(self) -> None:
        pass

    def fill_lab_room(self):
        pass

    def init_population(self):
        # Initialize the population array
        population = np.empty((3, self.calc_max_time() * 2), dtype=object)

        # Common function to calculate patient times
        def schedule_patient(patient, room_avail_time, lab_avail_time):
            patient.start_op_time = max(room_avail_time, patient.start_op_time)
            patient.exit_op_time = patient.start_op_time + patient.op_time
            room_avail_time = patient.exit_op_time

            if patient.type >= 2:  # Needs lab time
                patient.start_lab_time = max(lab_avail_time, patient.exit_op_time)
                patient.exit_lab_time = patient.start_lab_time + patient.lab_time
                lab_avail_time = patient.exit_lab_time

            if patient.type == 3:  # Needs return time
                patient.start_return_time = max(room_avail_time, patient.exit_lab_time)
                patient.exit_return_time = patient.start_return_time + patient.return_time
                room_avail_time = patient.exit_return_time

            return room_avail_time, lab_avail_time

        # Schedule patients in A and B rooms
        room_avail_time_a, lab_avail_time_a = 0, 0
        for patient in self.a_room:
            room_avail_time_a, lab_avail_time_a = schedule_patient(patient, room_avail_time_a, lab_avail_time_a)

        room_avail_time_b, lab_avail_time_b = 0, 0
        for patient in self.b_room:
            room_avail_time_b, lab_avail_time_b = schedule_patient(patient, room_avail_time_b, lab_avail_time_b)

        return population

    @staticmethod
    def generate_father_mother(a_room: list[Patient], b_room: list[Patient]) -> (Patient, Patient):
        """
        Generate a father and a mother
        :param a_room:
        :param b_room:
        :return father, mother:
        """
        select_room: int = rd.randint(0, 1)
        if select_room == 0:
            father = rd.choice(a_room)
            mother = rd.choice(a_room)
        else:
            father = rd.choice(b_room)
            mother = rd.choice(b_room)
        return father, mother

    def crossover_self_correction(self, father, mother):
        if father.type >= 2:
            if father.start_lab_time < father.exit_op_time:
                father.start_lab_time = father.exit_op_time
                father.exit_lab_time = father.start_lab_time + father.lab_time
            if father.type == 3:
                if father.start_return_time < father.exit_op_time:
                    father.start_return_time = father.exit_op_time
                    father.exit_return_time = father.start_return_time + father.return_time
                if father.start_return_time < father.exit_lab_time:
                    father.start_return_time = father.exit_lab_time
                    father.exit_return_time = father.start_return_time + father.lab_time

        if mother.type >= 2:
            if mother.start_lab_time < mother.exit_op_time:
                mother.start_lab_time = mother.exit_op_time
                mother.exit_lab_time = mother.start_lab_time + mother.lab_time
            if mother.type == 3:
                if mother.start_return_time < mother.exit_op_time:
                    mother.start_return_time = mother.exit_op_time
                    mother.exit_return_time = mother.start_return_time + mother.return_time
                if mother.start_return_time < mother.exit_lab_time:
                    mother.start_return_time = mother.exit_lab_time
                    mother.exit_return_time = mother.start_return_time + mother.lab_time

    def can_swap(self, patient_a, patient_b):
        # 檢查操作時間是否可以交換
        if (patient_a.start_op_time < patient_b.exit_op_time and patient_a.exit_op_time > patient_b.start_op_time):
            return False
        # 如果有實驗室時間，也需要檢查
        if patient_a.type >= 2 and patient_b.type >= 2:
            if (
                    patient_a.start_lab_time < patient_b.exit_lab_time and patient_a.exit_lab_time > patient_b.start_lab_time):
                return False
        # 如果有返回時間，也需要檢查
        if patient_a.type == 3 and patient_b.type == 3:
            if (
                    patient_a.start_return_time < patient_b.exit_return_time and patient_a.exit_return_time > patient_b.start_return_time):
                return False
        return True

    def crossover(self, a_room, b_room):
        father, mother = self.generate_father_mother(a_room, b_room)
        # 嘗試交叉操作，需要確認是否可以交換
        if self.can_swap(father, mother):
            # 交換操作時間
            father.start_op_time, mother.start_op_time = mother.start_op_time, father.start_op_time
            father.exit_op_time, mother.exit_op_time = mother.exit_op_time, father.exit_op_time
            # 如有需要，交換實驗室和返回時間
            if father.type >= 2 and mother.type >= 2:
                father.start_lab_time, mother.start_lab_time = mother.start_lab_time, father.start_lab_time
                father.exit_lab_time, mother.exit_lab_time = mother.exit_lab_time, father.exit_lab_time
            if father.type == 3 and mother.type == 3:
                father.start_return_time, mother.start_return_time = mother.start_return_time, father.start_return_time
                father.exit_return_time, mother.exit_return_time = mother.exit_return_time, father.exit_return_time

    def write_to_population(self, a_room, b_room):
        """
        RISK: the schedule of patient may overwrite
        Writes the populations to the pipeline
        :param a_room:
        :param b_room:
        :return population:
        """
        population = np.empty((3, int(self.calc_max_time() * 2)), dtype=object)  # a ndarray
        # do a room first
        a_room_copy = a_room
        b_room_copy = b_room

        # do a room first
        for patient in a_room_copy:
            if patient.type == 1:  # type 1
                population[0, patient.start_op_time:patient.exit_op_time] = patient
            elif patient.type == 2:
                population[0, patient.start_op_time:patient.exit_op_time] = patient
                population[2, patient.start_lab_time:patient.exit_lab_time] = patient
            else:
                population[0, patient.start_op_time:patient.exit_op_time] = patient
                population[2, patient.start_lab_time:patient.exit_lab_time] = patient
                population[0, patient.start_return_time_time:patient.exit_return_time] = patient
            # do a room first
        for patient in b_room_copy:
            if patient.type == 1:  # type 1
                population[1, patient.start_op_time:patient.exit_op_time] = patient
            elif patient.type == 2:
                population[1, patient.start_op_time:patient.exit_op_time] = patient
                population[2, patient.start_lab_time:patient.exit_lab_time] = patient
            else:
                population[1, patient.start_op_time:patient.exit_op_time] = patient
                population[2, patient.start_lab_time:patient.exit_lab_time] = patient
                population[1, patient.start_return_time_time:patient.exit_return_time] = patient
        return population

    @staticmethod
    def calc_conflict_times(a_room: list[Patient], b_room: list[Patient]) -> int:
        """
        Calculate the conflict times between two patients
        :param a_room:
        :param b_room:
        :return conflict:
        """
        conflict = 0
        patient_set_a = set()
        patient_set_b = set()
        patient_set_lab = set()
        for patient in a_room:
            if patient.type == 1:
                for t in range(patient.start_op_time, patient.exit_op_time):
                    if t in patient_set_a:
                        conflict += 1
                        break
                for val in range(patient.start_op_time, patient.exit_op_time):
                    patient_set_a.add(val)
            elif patient.type == 2:
                for t in range(patient.start_op_time, patient.exit_op_time):
                    if t in patient_set_a:
                        conflict += 1
                        break
                for val in range(patient.start_op_time, patient.exit_op_time):
                    patient_set_a.add(val)

                for t in range(patient.start_lab_time, patient.exit_lab_time):
                    if t in patient_set_lab:
                        conflict += 1
                        break
                for val in range(patient.start_lab_time, patient.exit_lab_time):
                    patient_set_lab.add(val)
            elif patient.type == 3:
                for t in range(patient.start_op_time, patient.exit_op_time):
                    if t in patient_set_a:
                        conflict += 1
                        break
                for val in range(patient.start_op_time, patient.exit_op_time):
                    patient_set_a.add(val)
                for t in range(patient.start_lab_time, patient.exit_lab_time):
                    if t in patient_set_lab:
                        conflict += 1
                        break
                for val in range(patient.start_lab_time, patient.exit_lab_time):
                    patient_set_lab.add(val)
                for t in range(patient.return_time, patient.exit_return_time):
                    if t in patient_set_a:
                        conflict += 1
                        break
                for val in range(patient.return_time, patient.exit_return_time):
                    patient_set_a.add(val)
        for patient in b_room:
            if patient.type == 1:
                for t in range(patient.start_op_time, patient.exit_op_time):
                    if t in patient_set_b:
                        conflict += 1
                        break
                for val in range(patient.start_op_time, patient.exit_op_time):
                    patient_set_b.add(val)
            elif patient.type == 2:
                for t in range(patient.start_op_time, patient.exit_op_time):
                    if t in patient_set_b:
                        conflict += 1
                        break
                for val in range(patient.start_op_time, patient.exit_op_time):
                    patient_set_b.add(val)

                for t in range(patient.start_lab_time, patient.exit_lab_time):
                    if t in patient_set_lab:
                        conflict += 1
                        break
                for val in range(patient.start_lab_time, patient.exit_lab_time):
                    patient_set_lab.add(val)
            elif patient.type == 3:
                for t in range(patient.start_op_time, patient.exit_op_time):
                    if t in patient_set_b:
                        conflict += 1
                        break
                for val in range(patient.start_op_time, patient.exit_op_time):
                    patient_set_b.add(val)
                for t in range(patient.start_lab_time, patient.exit_lab_time):
                    if t in patient_set_lab:
                        conflict += 1
                        break
                for val in range(patient.start_lab_time, patient.exit_lab_time):
                    patient_set_lab.add(val)
                for t in range(patient.return_time, patient.exit_return_time):
                    if t in patient_set_b:
                        conflict += 1
                        break
                for val in range(patient.return_time, patient.exit_return_time):
                    patient_set_b.add(val)
        return conflict



    def calc_continuous_time_bonus(self, a_room, b_room):
        """Calculate bonus for continuous time blocks used"""
        bonus = 0
        for room in [a_room, b_room]:
            last_end_time = 0
            for patient in sorted(room, key=lambda x: x.start_op_time):
                if patient.start_op_time == last_end_time:
                    bonus += 10  # Adjust bonus value as needed
                last_end_time = patient.exit_op_time
        return bonus

    def calc_idle_time_penalty(self, a_room, b_room):
        """Calculate penalty for idle times between procedures"""
        penalty = 0
        for room in [a_room, b_room]:
            last_end_time = 0
            for patient in sorted(room, key=lambda x: x.start_op_time):
                idle_time = patient.start_op_time - last_end_time
                if idle_time > 10:  # Adjust idle time threshold as needed
                    penalty += idle_time * 0.5  # Adjust penalty rate as needed
                last_end_time = patient.exit_op_time
        return penalty

    def calc_all_time_fitness(self, a_room, b_room):
        """Calculate overall fitness considering the latest time, continuity, and idleness"""
        latest_time = calc_latest_time(a_room, b_room)
        continuous_bonus = self.calc_continuous_time_bonus(a_room, b_room)
        idle_penalty = self.calc_idle_time_penalty(a_room, b_room)
        fitness = latest_time - idle_penalty + continuous_bonus
        return fitness

    @staticmethod
    def calc_rule_illegal_fitness(a_room: list[Patient], b_room: list[Patient]) -> float:
        """
        Calculate a patient have illegal condition e.g. lab before op or return before lab...
        :param a_room:
        :param b_room:
        :return fitness:
        """
        illegal_count = 0
        fitness = 0
        for i in a_room:
            if i.type == 2:
                if i.start_lab_time < i.exit_op_time:
                    fitness += 20
                    illegal_count += 1
            elif i.type == 3:
                if i.start_lab_time < i.exit_return_time:
                    fitness += 20
                    illegal_count += 1
                if i.start_op_time < i.exit_lab_time:
                    fitness += 20
                    illegal_count += 1
                if i.start_return_time < i.exit_lab_time and i.start_op_time < i.exit_return_time:
                    fitness += 30
                    illegal_count += 1
                if i.start_op_time < i.exit_return_time and i.start_lab_time < i.exit_op_time:
                    fitness += 30
                    illegal_count += 1
                if i.start_lab_time < i.exit_return_time and i.start_op_time < i.exit_lab_time:
                    fitness += 30
                    illegal_count += 1
        for i in b_room:
            if i.type == 2:
                if i.start_lab_time < i.exit_op_time:
                    fitness += 20
                    illegal_count += 1
            elif i.type == 3:
                if i.start_lab_time < i.exit_return_time:
                    fitness += 20
                    illegal_count += 1
                if i.start_op_time < i.exit_lab_time:
                    fitness += 20
                    illegal_count += 1
                if i.start_return_time < i.exit_lab_time and i.start_op_time < i.exit_return_time:
                    fitness += 30
                    illegal_count += 1
                if i.start_op_time < i.exit_return_time and i.start_lab_time < i.exit_op_time:
                    fitness += 30
                    illegal_count += 1
                if i.start_lab_time < i.exit_return_time and i.start_op_time < i.exit_lab_time:
                    fitness += 30
                    illegal_count += 1
            # print(illegal_count)
        return fitness / illegal_count * 100

    def mutate(self, a_room, b_room):
        # 为 a_room 中的病人应用突变
        for patient in a_room:
            self.mutate_time(patient, a_room)
        # 为 b_room 中的病人应用突变
        for patient in b_room:
            self.mutate_time(patient, b_room)

    def mutate_time(self, patient, room):
        # 随机调整时间
        offset = rd.randint(-10, 10)
        new_start_time = max(0, patient.start_op_time + offset)
        new_exit_time = new_start_time + patient.op_time
        if self.is_valid_time(new_start_time, new_exit_time, patient, room):
            patient.start_op_time = new_start_time
            patient.exit_op_time = new_exit_time
            # 如果有实验室时间
            if patient.type >= 2:
                new_lab_start = max(0, patient.start_lab_time + offset)
                new_lab_exit = new_lab_start + patient.lab_time
                if self.is_valid_time(new_lab_start, new_lab_exit, patient, room):
                    patient.start_lab_time = new_lab_start
                    patient.exit_lab_time = new_lab_exit
            # 如果有返回时间
            if patient.type == 3:
                new_return_start = max(0, patient.start_return_time + offset)
                new_return_exit = new_return_start + patient.return_time
                if self.is_valid_time(new_return_start, new_return_exit, patient, room):
                    patient.start_return_time = new_return_start
                    patient.exit_return_time = new_return_exit

    def is_valid_time(self, new_start_time, new_exit_time, patient, room):
        """
        Check if the new time range conflicts with any other patients in the room.
        """
        for p in room:
            if p != patient:
                # Check if the time overlaps with another patient's operation, lab, or return time
                if (new_start_time < p.exit_op_time and new_exit_time > p.start_op_time) or \
                        (
                                patient.type >= 2 and p.type >= 2 and new_start_time < p.exit_lab_time and new_exit_time > p.start_lab_time) or \
                        (
                                patient.type == 3 and p.type == 3 and new_start_time < p.exit_return_time and new_exit_time > p.start_return_time):
                    return False
        return True

    def elite_select(self, patient_rooms):
        """
        Select elite chromosomes
        :param patient_rooms:
        :return elite_list_return:
        """
        elite_list = []
        elite_list_return = []
        cut_elite_list_return = []
        elite_fitness = []
        for i in range(len(patient_rooms)):
            a_room = patient_rooms[i][0]  # list
            b_room = patient_rooms[i][1]

            all_time_fitness = self.calc_all_time_fitness(a_room, b_room)
            rule_illegal_fitness = self.calc_rule_illegal_fitness(a_room, b_room)
            # print(all_time_fitness, " ", rule_illegal_fitness)
            log_fitness(all_time_fitness, rule_illegal_fitness)
            total_fitness = all_time_fitness + rule_illegal_fitness * 2
            elite_list.append(patient_rooms)  # list include ([])
            elite_fitness.append(total_fitness)
        # sort
        def partition(arr,arr_list, low, high):
            i = (low -1)
            pivot = arr[high]
            for j in range(low,high):
                if arr[j] <= pivot:
                    i = i + 1
                    arr[i], arr[j] = arr[j], arr[i]
                    arr_list[i], arr_list[j] = arr_list[j], arr_list[i]
            arr[i + 1], arr[high] = arr[high], arr[i + 1]
            arr_list[i + 1], arr_list[high] = arr_list[high], arr_list[i + 1]
            return (i + 1)

        def QS(arr, arr_list, low, high):
            if low < high:
                pi = partition(arr, arr_list, low, high)
                QS(arr, arr_list, low, pi - 1)
                QS(arr, arr_list, pi + 1, high)

        QS(elite_fitness, elite_list, 0, len(elite_fitness)-1)

        '''
        for k in range(0, len(elite_fitness)):
            for j in range(0, len(elite_fitness)):
                if elite_fitness[k] > elite_fitness[j]:
                    elite_fitness[k], elite_fitness[j] = elite_fitness[j], elite_fitness[k]
                    elite_list[k], elite_list[j] = elite_list[j], elite_list[k]
        '''

        # select elite
        for j in range(0, int(self.elite_percent * len(elite_fitness))):
            elite_list_return.append(elite_list[j])
        # select front 100
        if len(elite_list_return) >= 100:
            for i in range(0, 100):
                cut_elite_list_return.append(elite_list_return[i])
                return cut_elite_list_return
        else:
            return elite_list_return

    def generation(self):
        """
        To run generation
        :return a_room, b_room:
        """
        a_room = copy.deepcopy(self.a_room)  # init a_room
        b_room = copy.deepcopy(self.b_room)  # init_b_room
        patient_rooms = []  # list for store tuple of a b room
        for i in range(0, self.generations):
            patient_rooms.append((a_room, b_room))
            for j in range(0, self.populations):
                print("Now generation:" + str(i) + " Now population:" + str(j))
                self.crossover(a_room, b_room)
                self.mutate(a_room, b_room)
                patient_rooms.append((a_room, b_room))
            elite_list = self.elite_select(patient_rooms)  # [()]
            a_room, b_room = copy.deepcopy(elite_list[0][0][0]), copy.deepcopy(elite_list[0][0][1])
        return a_room, b_room
