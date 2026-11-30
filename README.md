1.Software requirement: Python
                        Install numpy, random, heapq
2.Run instruction: run in terminal: airport_security_checking_simulation.py
                   For initial output, enter: arrival_rate=23.21, dvc_time=0.75, sc_time=2.0
                   For output with 10% arrival rate increased, enter:arrival_rate=25.53, dvc_time=0.75, sc_time=2.0
                   For output with 20% arrival rate increased, enter:arrival_rate=27.85, dvc_time=0.75, sc_time=2.0
                   For output with 20% sc service time increased, enter:arrival_rate=23.21, dvc_time=0.75, sc_time=2.4
3.seeds and configuration:
random seed(0 to 29)/seed:30
arrival rate:23.21passenger/minutes
Simulation time:360 minutes (with first 60 minutes as warm-up)
Baseline: 50DVC + 50SC (multiple queue)
Alternative1: 50DVC + 50SC (single queue)
Alternative2: 40DVC + 60SC (single queue)
