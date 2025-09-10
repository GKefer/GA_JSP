## All procedures


### Defination
1. Generation: given amount of population
2. Population: pipeline
3. Chromosome: a patient
4. gene: working status(e.g. OP LAB Ret)

### GA Procesure
Initial generation
    First generation need to:<br>
        1. read patient list from file<br>
        2. generate a population<br>
        3. 2 chromosome calls father and mother<br>
        4. after crossover will get 2 chromosome save to new_chromosome
        5. 


### Pseudo code for whole system
```py
new_generation = []
new_generation.append(self.pipe_line)
for i in range(0, generation):
    for j in range(0, population):
        father, mother = get_chromosome(new_generation) # select
        new_popu1, new_popu2 = crossover(father,mother) # crossover
        ### mutate here 
        elite_list.append(new_popu1)
        elite_list.append(new_popu2)
    elite_population = evaulate(elite_list) # evaluate 20%
    new_generation = select_population(elite_population) 
    
```

### Pseudo code for init population

```python
def calc_max_time(self):
        A_total_op_time = 0
        B_total_op_time = 0
        Lab_total_time = 0
        for patient in self.A_waiting_room:
            A_total_op_time = A_total_op_time + patient.op_time + patient.return_time
            Lab_total_time = Lab_total_time + patient.lab_time
        for patient in self.B_waiting_room:
            B_total_op_time = B_total_op_time + patient.op_time + patient.return_time
            Lab_total_time = Lab_total_time + patient.lab_time
        return max(A_total_op_time, B_total_op_time, Lab_total_time)
```
Description: Need to calculate max time for pipeline length

```py
population = np.empty((3, int(max_time * 2)), dtype=object) # a ndarray



```
Description:
every pipeline is a population, so we need to initial it<br>
Quantity: 1 






### Pseudo code for crossover

```py
def get_chromosome(generation):
    return rd.choices(generation, k=2)


father, mother = get_chromosome(new_generation)


def crossover(self, father, mother):
    new_chro1 = self.pipe_line()
    new_chro2 = self.pipe_line()  # pop
    swap_times = rd.randint(0, 1)
    while (swap_times):  # if swap_time == 1 save to new_chro1 
        father_gene = select_gene(father)  # select a time status
        mother_gene = select_gene(mother)
        if (father_gene.department == mother_gene.department):
            if (father_gene.type == 1):
                if (mother_gene.type == 1):
                    # swap op-op or swap op-empty
                    ### op-op    
                    father_start_time = father_gene.start_op_time
                    father_exit_time = father_gene.exit_op_time
                    mother_start_time = mother_gene.start_op_time
                    mother_exit_time = mother_gene.exit_op_time
                    father_start_time, father_exit_time = mother_start_time, mother_exit_time

                elif (mother_gene.type == 2):
                # swap op-op 
                elif (mother_gene.type == 3):
            # swap op-op op-ret or multi
            elif (father_gene.type == 2):
                if (mother_gene.type == 1):
                # swap op-op or swap op-empty
                elif (mother_gene.type == 2):
                # swap op-op or swap lab-lab or multi
                elif (mother_gene.type == 3):
            # swap op-op or swap lab-lab op-ret or multi
            elif (father_gene.type == 3):
                if (mother_gene.type == 1):
                # swap op-op or op-empty
                elif (mother_gene.type == 2):
                # swap op-op or swap lab-lab or multi
                elif (mother_gene.type == 3):
            # swap op-op or swap lab-lab or swap ret-ret or op-ret or multi

        else:
        # swap lab-lab
        swap_times -= 1
    avoid_confilct()



```


### calc_max_time

```py
def calc_max_time(self):
    A_total_op_time = 0
    B_total_op_time = 0
    Lab_total_time = 0
    for patient in self.A_waiting_room:
        A_total_op_time = A_total_op_time + patient.op_time + patient.return_time
        Lab_total_time = Lab_total_time + patient.lab_time
    for patient in self.B_waiting_room:
        B_total_op_time = B_total_op_time + patient.op_time + patient.return_time
        Lab_total_time = Lab_total_time + patient.lab_time
        return max(A_total_op_time, B_total_op_time, Lab_total_time)
```

Description:
This function is for calculate the maximum pipeline time 

### Init_pipeline

```pycon
def init_pipeline(self):
    max_time = self.calc_max_time()
    pipe_line = np.empty((3, int(max_time * 1.5)), dtype=object)
    A_waiting_room = (self.A_waiting_room)
    B_waiting_room = (self.B_waiting_room)

    # methods
    def avoid_conflict(start_time, expect_exit_time):
        offset = 0
        for i in range(start_time, expect_exit_time):
            if pipe_line[2][i] != None:
                offset = i - start_time
        return offset + start_time

    # A room
    now_time = 0
    for patient in A_waiting_room:  # type 1
        patient.start_op_time = now_time
        now_time += patient.op_time
        patient.exit_op_time = now_time - 1
        pipe_line[0, patient.start_op_time:patient.exit_op_time + 1] = patient  # tag to pipeline
        # print(f"A - Patient ID: {patient.id}, Op Time: {patient.start_op_time} to {patient.exit_op_time}")
        if patient.type > 1:  # type 2 3
            now_time = avoid_conflict(now_time, now_time + patient.lab_time)
            patient.start_lab_time = now_time
            now_time += patient.lab_time
            patient.exit_lab_time = now_time - 1
            pipe_line[2, patient.start_lab_time:patient.exit_lab_time + 1] = patient

            if patient.type == 3:  # type 3
                patient.start_return_time = now_time
                now_time = now_time + patient.return_time
                patient.exit_return_time = now_time - 1
                pipe_line[0, patient.start_return_time:patient.exit_return_time + 1] = patient

    # B room
    now_time = 0
    for patient in B_waiting_room:  # type 1
        patient.start_op_time = now_time
        now_time += patient.op_time
        patient.exit_op_time = now_time - 1
        pipe_line[1, patient.start_op_time:patient.exit_op_time + 1] = patient  # tag to pipeline
        # print(f"B - Patient ID: {patient.id}, Op Time: {patient.start_op_time} to {patient.exit_op_time}")
        if patient.type > 1:  # type 2 3
            now_time = avoid_conflict(now_time, now_time + patient.lab_time)
            patient.start_lab_time = now_time
            now_time += patient.lab_time
            patient.exit_lab_time = now_time - 1
            pipe_line[2, patient.start_lab_time:patient.exit_lab_time + 1] = patient

            if patient.type == 3:  # type 3
                patient.start_return_time = now_time
                now_time = now_time + patient.return_time
                patient.exit_return_time = now_time - 1
                pipe_line[1, patient.start_return_time:patient.exit_return_time + 1] = patient
    self.pipe_line = pipe_line
```
Description:
Pipeline will seen as a population in the GA