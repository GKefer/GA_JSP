class Patient:
    def __init__(self, department: str, id: int, type: int, op_time: int, lab_time: int, return_time: int):
        self.department = department
        self.id = id
        self.type = type
        self.op_time = op_time
        self.lab_time = lab_time
        self.return_time = return_time

        self.start_op_time = 0
        self.exit_op_time = 0
        self.start_lab_time = 0
        self.exit_lab_time = 0
        self.start_return_time = 0
        self.exit_return_time = 0
