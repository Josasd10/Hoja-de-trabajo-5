import simpy
import random
import statistics
import matplotlib.pyplot as plt

RANDOM_SEED = 42

def proceso(env, ram, cpu, instrucciones_por_quantum, tiempos):
    llegada = env.now
    memoria = random.randint(1, 10)
    instrucciones = random.randint(1, 10)

    yield ram.get(memoria)

    while instrucciones > 0:
        with cpu.request() as req:
            yield req
            ejecutar = min(instrucciones_por_quantum, instrucciones)
            yield env.timeout(1)
            instrucciones -= ejecutar

        if instrucciones <= 0:
            break

        decision = random.randint(1, 21)
        if decision == 1:
            yield env.timeout(1)

    yield ram.put(memoria)
    tiempos.append(env.now - llegada)


def generador(env, num_procesos, intervalo, ram, cpu, instrucciones_por_quantum, tiempos):
    for _ in range(num_procesos):
        env.process(proceso(env, ram, cpu, instrucciones_por_quantum, tiempos))
        yield env.timeout(random.expovariate(1.0 / intervalo))


def simular(num_procesos, intervalo):
    random.seed(RANDOM_SEED)

    env = simpy.Environment()
    ram = simpy.Container(env, init=100, capacity=100)
    cpu = simpy.Resource(env, capacity=1)

    tiempos = []

    env.process(generador(env, num_procesos, intervalo, ram, cpu, 3, tiempos))
    env.run()

    return statistics.mean(tiempos), statistics.stdev(tiempos)


if __name__ == "__main__":

    procesos_lista = [25, 50, 100, 150, 200]
    resultados = []

    for n in procesos_lista:
        prom, std = simular(n, intervalo=10)
        print(f"{n} procesos → Promedio: {prom:.2f}, Std: {std:.2f}")
        resultados.append(prom)

    plt.plot(procesos_lista, resultados)
    plt.xlabel("Número de procesos")
    plt.ylabel("Tiempo promedio")
    plt.title("Intervalo = 10")
    plt.show()