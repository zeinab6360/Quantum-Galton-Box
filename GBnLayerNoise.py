# -*- coding: utf-8 -*-
"""
Created on Sun Aug 10 17:11:54 2025

@author: Zeinab
"""
from qiskit_ibm_runtime import QiskitRuntimeService

# بارگذاری سرویس
service = QiskitRuntimeService()

#avalable backend systems
backends = service.backends()
print("Available backends for your account:")
for backend in backends:
    print("-", backend.name)


# token: 
QiskitRuntimeService.save_account(channel="ibm_quantum_platform", token="",overwrite=True)


service = QiskitRuntimeService(channel="ibm_quantum_platform",
                               instance="Red")

# -*- coding: utf-8 -*-
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from qiskit.visualization import plot_histogram
from qiskit_aer.noise import NoiseModel
from qiskit_ibm_runtime import QiskitRuntimeService
import matplotlib.pyplot as plt

# ---- اتصال به اکانت IBM Quantum (فقط بار اول لازم است) ----
# QiskitRuntimeService.save_account(channel="ibm_quantum", token="توکن_خودت", overwrite=True)
service = QiskitRuntimeService()

# noise from real hardware
backend_real = service.backend("ibm_brisbane")
noise_model = NoiseModel.from_backend(backend_real)

# ---- ورودی ----
n = int(input("Enter the number of layers: "))
num_qubits = 2 * (n + 1)
s_initial = num_qubits // 2
qc = QuantumCircuit(num_qubits, num_qubits)

# ---- حالت اولیه ----
qc.h(0)
qc.x(s_initial)

# 
def run_layer(qc, s):
    
    qc.cswap(0, s, s-1)
    qc.cx(s, 0)
    qc.cswap(0, s, s+1)

# 
s_values = [s_initial]
for i in range(1, n + 1):
    if i == 1:
        run_layer(qc, s_initial)
    else:
        qc.reset(0)
        qc.h(0)
        new_s_values = []
        for s in s_values:
            new_s_values.append(s - 1)
            new_s_values.append(s + 1)
        # 
        unique_values = []
        for sv in new_s_values:
            if not unique_values or unique_values[-1] != sv:
                unique_values.append(sv)
        s_values = unique_values
        # 
        for idx, s in enumerate(s_values):
            run_layer(qc, s)
            if idx % 2 == 0:  # s-
                qc.cx(s + 1, 0)
            else:  # s+
                if i > 2:
                    qc.cx(s + 1, 0)

# 
for idx, q in enumerate(range(1, num_qubits, 2)):
    qc.measure(q, idx)

# 
backend_ideal = AerSimulator()
qc_ideal = transpile(qc, backend_ideal)
result_ideal = backend_ideal.run(qc_ideal, shots=1000).result()
counts_ideal = result_ideal.get_counts()

# 
backend_noisy = AerSimulator(noise_model=noise_model)
qc_noisy = transpile(qc, backend_noisy)
result_noisy = backend_noisy.run(qc_noisy, shots=1000).result()
counts_noisy = result_noisy.get_counts()

#
plot_histogram([counts_ideal, counts_noisy],
               legend=["Ideal", "Noisy (ibmq_belem)"],
               title=f"Comparison for {n} layers",
               figsize=(12,6))
plt.show()


qc.draw('mpl')
# 
print("Noise model from backend:")
print(noise_model)

# 
plot_histogram([counts_ideal, counts_noisy],
               legend=["Ideal", f"Noisy ({backend_real.name})"],
               title=f"Comparison for {n} layers",
               figsize=(12, 6))
plt.show()

# -
qc.draw('mpl')
plt.show()