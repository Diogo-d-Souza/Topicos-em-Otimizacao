import pandas as pd
import random
import math
from datetime import time

base_service = pd.read_excel("base 1.xlsx")
base_arrivals = pd.read_excel("base 2.xlsx")

def time_to_minutes(t):
    if isinstance(t, time):
        return t.hour * 60 + t.minute + t.second / 60
    return None

base_service["TEMPO_MIN"] = base_service["TEMPO DE CARREGAMENTO"].apply(time_to_minutes)
service_times = base_service["TEMPO_MIN"].dropna().tolist()

base_arrivals["HORARIO_MIN"] = base_arrivals["HORARIO"].apply(time_to_minutes)
arrival_times = base_arrivals["HORARIO_MIN"].dropna().tolist()

# Isso serve somenta pra limitar a quantidade de caminhões que serão utilizados na simulação.
N = min(25, len(arrival_times), len(service_times))
arrival_times = sorted(arrival_times[:N])
service_times = service_times[:N]

NUM_DOCKS = 2

def simulate(order):
    dock_free = [0] * NUM_DOCKS
    total_wait = 0
    end_times = []

    for idx in order:
        arrival = arrival_times[idx]
        service = service_times[idx]

        dock = dock_free.index(min(dock_free))
        start = max(arrival, dock_free[dock])
        wait = start - arrival
        finish = start + service

        dock_free[dock] = finish
        total_wait += wait
        end_times.append(finish)

    makespan = max(end_times)
    return total_wait, makespan

def simulated_annealing(iterations=800, T0=100, alpha=0.97):
    n = len(arrival_times)
    current = list(range(n))
    random.shuffle(current)

    current_cost, _ = simulate(current)
    best = current[:]
    best_cost = current_cost
    T = T0

    for _ in range(iterations):
        i, j = random.sample(range(n), 2)
        neighbor = current[:]
        neighbor[i], neighbor[j] = neighbor[j], neighbor[i]

        neighbor_cost, _ = simulate(neighbor)
        delta = neighbor_cost - current_cost

        if delta < 0 or random.random() < math.exp(-delta / T):
            current = neighbor
            current_cost = neighbor_cost
            if current_cost < best_cost:
                best = current[:]
                best_cost = current_cost

        T *= alpha

    return best, best_cost

initial_order = list(range(len(arrival_times)))
initial_wait, initial_makespan = simulate(initial_order)

best_order, _ = simulated_annealing()
best_wait, best_makespan = simulate(best_order)

print("Tempo total de espera (ordem original):", initial_wait)
print("Makespan (ordem original):", initial_makespan)
print("Tempo total de espera (otimizado):", best_wait)
print("Makespan (otimizado):", best_makespan)
