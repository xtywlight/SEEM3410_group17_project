import heapq
import random
import numpy as np

arrival_rate=float(input("Enter arrival rate: "))
dvc_time=float(input("Enter dvc service time: "))
sc_time=float(input("Enter sc service time: "))
#original input parameter
#arrival_rate = 23.21
#dvc_time = 0.75
#sc_time = 2.0
warmup_time = 60
total_time = 360
replications = 30

def simulate(num_dvc, num_sc, is_baseline, s):
    random.seed(s)
    fel = []
    
    heapq.heappush(fel, (random.expovariate(arrival_rate), 2, 'arrival', None))
    
    if is_baseline:
        dvc_queues = [[] for _ in range(num_dvc)]
        sc_queues = [[] for _ in range(num_dvc)]
        dvc_busy = [0] * num_dvc
        sc_busy = [0] * num_dvc
    else:
        dvc_queue, sc_queue = [], []
        dvc_busy, sc_busy = 0, 0

    result = []
    
    while fel:
        t, _, event_type, passenger = heapq.heappop(fel)
        if t >= total_time:
            break
        
        if event_type == 'arrival':
            heapq.heappush(fel, (t + random.expovariate(arrival_rate), 2, 'arrival', None))
            new_passenger = {'arrival': t, 'ch': random.randint(0, num_dvc-1) if is_baseline else None}
            
            if is_baseline:
                ch = new_passenger['ch']
                if dvc_busy[ch] == 0:
                    dvc_busy[ch] = 1
                    heapq.heappush(fel, (t + random.expovariate(1/dvc_time), 0, 'finish_dvc', new_passenger))
                else:
                    dvc_queues[ch].append(new_passenger)
            else:
                if dvc_busy < num_dvc:
                    dvc_busy += 1
                    heapq.heappush(fel, (t + random.expovariate(1/dvc_time), 0, 'finish_dvc', new_passenger))
                else:
                    dvc_queue.append(new_passenger)

        elif event_type == 'finish_dvc':
            if is_baseline:
                ch = passenger['ch']
                dvc_busy[ch] = 0
                if dvc_queues[ch]:
                    next_passenger = dvc_queues[ch].pop(0)
                    dvc_busy[ch] = 1
                    heapq.heappush(fel, (t + random.expovariate(1/dvc_time), 0, 'finish_dvc', next_passenger))
                
                if sc_busy[ch] == 0:
                    sc_busy[ch] = 1
                    heapq.heappush(fel, (t + random.expovariate(1/sc_time), 0, 'finish_sc', passenger))
                else:
                    sc_queues[ch].append(passenger)
            else:
                dvc_busy -= 1
                if dvc_queue:
                    next_passenger = dvc_queue.pop(0)
                    dvc_busy += 1
                    heapq.heappush(fel, (t + random.expovariate(1/dvc_time), 0, 'finish_dvc', next_passenger))
                
                if sc_busy < num_sc:
                    sc_busy += 1
                    heapq.heappush(fel, (t + random.expovariate(1/sc_time), 0, 'finish_sc', passenger))
                else:
                    sc_queue.append(passenger)

        elif event_type == 'finish_sc':
            if t >= warmup_time:
                result.append(t - passenger['arrival'])
                
            if is_baseline:
                ch = passenger['ch']
                sc_busy[ch] = 0
                if sc_queues[ch]:
                    next_passenger = sc_queues[ch].pop(0)
                    sc_busy[ch] = 1
                    heapq.heappush(fel, (t + random.expovariate(1/sc_time), 0, 'finish_sc', next_passenger))
            else:
                sc_busy -= 1
                if sc_queue:
                    next_passenger = sc_queue.pop(0)
                    sc_busy += 1
                    heapq.heappush(fel, (t + random.expovariate(1/sc_time), 0, 'finish_sc', next_passenger))

    return result

if __name__ == "__main__":
    print(f"Running Simulation ({replications} replications per policy)")
    result_base = []
    result_alt1 = []
    result_alt2 = []

    for i in range(replications):
        baseline=simulate(50,50,True,i)
        if baseline:
            result_base.append(np.mean(baseline))
        alternative1=simulate(50,50,False,i)
        if alternative1:
            result_alt1.append(np.mean(alternative1))
        alternative2=simulate(40,60,False,i)
        if alternative2:
            result_alt2.append(np.mean(alternative2))

    def output_statistic(policy,data):
        mean_st=np.mean(data)
        std_st=np.std(data, ddof=1)
        ci=1.96*std_st/np.sqrt(replications)
        print(f"{policy}: Mean={mean_st:.2f}, Std={std_st:.2f}, 95%CI=[{mean_st-ci:.2f},{mean_st+ci:.2f}]")

    print("Simulation Result:")
    print("Average system time (in minutes)")
    output_statistic("Baseline(50DVC + 50SC, multiple independent queue)", result_base)
    output_statistic("Alternative1 (50DVC + 50SC, single queue)", result_alt1)
    output_statistic("Alternative2 (40DVC + 60SC, single queue)", result_alt2)
    
    def ci_dif(policy1, data1, policy2, data2):
        dif=np.array(data1)-np.array(data2)
        dif_mean=np.mean(dif)
        dif_std=np.std(dif,ddof=1)
        dif_ci=1.96*dif_std/np.sqrt(replications)
        print(f"95% Confidence Interval difference between {policy1} and {policy2}: [{dif_mean-dif_ci:.2f}, {dif_mean+dif_ci:.2f}]")
    ci_dif("Baseline", result_base, "Alternative1", result_alt1)
    ci_dif("Baseline", result_base, "Alternative2", result_alt2)
