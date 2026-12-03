import serial
import datetime
import time
import matplotlib.pyplot as plt
import re
import numpy as np   # ← NECESARIO
from tensorflow.keras.models import load_model

import numpy as np

def normalize_sample(signal):
    """
    Normaliza una señal 1D usando min-max por muestra.
    Evita divisiones entre cero si la señal es plana.
    """
    signal = np.array(signal, dtype=float)

    min_val = signal.min()
    max_val = signal.max()

    # Evitar división entre cero
    if max_val - min_val == 0:
        return np.zeros_like(signal)

    normalized = (signal - min_val) / (max_val - min_val)

    return normalized


model = load_model("best_cnn.keras")

PORT = 'COM' + input("No. Puerto (COM): ")
BAUD_RATE = int(input("Baudios: "))
READING_TIME = 0.1 * 60

input("Presiona ENTER para comenzar la captura de datos...")


def extract_voltage(line):
    """Extrae un número como '2.74 mV' o '12.8 mV'."""
    line = line.strip()
    match = re.match(r'^([\d.]+)\s*mV?', line)
    if match:
        try:
            return float(match.group(1))
        except ValueError:
            return None
    return None


def collect_data():
    voltages = []  # Guardará los valores numéricos

    try:
        ser = serial.Serial(PORT, BAUD_RATE, timeout=1)
        print(f"Conectado a {PORT} con {BAUD_RATE} baudios")
        print(f"Capturando datos por: {READING_TIME} segundos")
        print("Presiona Ctrl+C para detener\n")

        time.sleep(2)
        start_time = time.time()

        while True:
            if (time.time() - start_time) >= READING_TIME:
                print("\nTiempo de captura completado.")
                break

            if ser.in_waiting > 0:
                data_line = ser.readline().decode('utf-8', errors='ignore').strip()

                if data_line:
                    print(data_line)
                    v = extract_voltage(data_line)
                    if v is not None:
                        voltages.append(v)

    except serial.SerialException as serial_error:
        print(f"Error de conexión serial: {serial_error}")
        return None

    except KeyboardInterrupt:
        print("\n\nCaptura detenida por el usuario.")

    finally:
        if 'ser' in locals() and ser.is_open:
            ser.close()
            print("Puerto serial cerrado")

    # Convertimos a array y lo regresamos
    return np.array(voltages, dtype=float)

data_array = collect_data()
data_array = normalize_sample(data_array)


if data_array is None:
    print("❌ No se capturaron datos.")
else:
    data_array = data_array[:2500]   # ← SOLO LAS PRIMERAS 2500

print("\n========== RESULTADO ==========")
print(f"Array capturado con {data_array.shape[0]} muestras")
print("Primeras 10 muestras:", data_array[:10])

if data_array is not None and data_array.shape[0] == 2500:

    # --- 1. Ajustar forma a lo que espera el modelo ---
    subject = data_array.reshape(1, 2500, 1)

    # --- 2. Hacer la predicción ---
    prediction = model.predict(subject)

    # --- 3. Clase con mayor probabilidad ---
    predicted_class = np.argmax(prediction)

    print("\n========== PREDICCIÓN ==========")
    print("Vector de salida:", prediction)
    print("Clase predicha:", predicted_class)

else:
    print("\n⚠ El array NO tiene exactamente 2500 muestras.")

