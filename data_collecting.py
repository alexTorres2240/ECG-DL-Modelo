import serial
import datetime
import time
import matplotlib.pyplot as plt
import re

print("========== CONFIGURANDO LECTURA DE DATOS ==========")

PORT = 'COM' + input("No. Puerto (COM): ")
BAUD_RATE = int(input("Baudios: "))
OUTPUT_FILE = 'data/' + input("Nombre del sujeto: ") + '_data.txt'
READING_TIME = float(input("Tiempo de captura de datos (min): ")) * 60

def extract_voltage(line):
    """Extrae el valor numérico de voltaje de una línea como '2.74 V'"""
    line = line.strip()
    
    match = re.match(r'^([\d.]+)\s*mV?', line)
    if match:
        try:
            return float(match.group(1))
        except ValueError:
            pass
    
    return None

def plot_data(filename):
    """Lee el archivo y grafica los datos de voltaje"""
    try:
        voltages = []
        timestamps = []
        
        print(f"\nLeyendo archivo: {filename}")
        
        with open(filename, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            
        if not lines:
            print("El archivo está vacío.")
            return
        
        print(f"\n--- Primeras líneas del archivo ({len(lines)} líneas totales) ---")
        for i, line in enumerate(lines[:5]):
            print(f"Línea {i+1}: {line.strip()}")
        print("---\n")
        
        for i, line in enumerate(lines):
            voltage = extract_voltage(line)
            if voltage is not None:
                voltages.append(voltage)
                timestamps.append(i)
        
        if not voltages:
            print("No se encontraron datos de voltaje para graficar.")
            print("\nPor favor, comparte un ejemplo de cómo se ven tus datos")
            print("para ajustar el patrón de extracción.")
            return
        
        plt.figure(figsize=(12, 6))
        plt.plot(timestamps, voltages, linewidth=1, color='#2E86AB')
        plt.xlabel('Muestra', fontsize=12)
        plt.ylabel('Voltaje', fontsize=12)
        plt.title(f'Registro de Voltaje - {filename}', fontsize=14, fontweight='bold')
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        plot_filename = filename.replace('.txt', '_grafica.png')
        plt.savefig(plot_filename, dpi=300)
        print(f"\nGráfica guardada como: {plot_filename}")
        
        print(f"\n========== ESTADÍSTICAS ==========")
        print(f"Total de muestras: {len(voltages)}")
        print(f"Voltaje mínimo: {min(voltages):.3f}")
        print(f"Voltaje máximo: {max(voltages):.3f}")
        print(f"Voltaje promedio: {sum(voltages)/len(voltages):.3f}")
        
        plt.show()
        
    except FileNotFoundError:
        print(f"Error: No se encontró el archivo {filename}")
    except Exception as e:
        print(f"Error al graficar los datos: {e}")

def collect_data():
    try:
        ser = serial.Serial(PORT, BAUD_RATE, timeout=1)
        print(f"Conectado a {PORT} con {BAUD_RATE} baudios")
        print(f"Guardando datos en: {OUTPUT_FILE}")
        print(f"Guardando datos por: {READING_TIME / 60} minutos")
        print(f"Presiona Ctrl+C para detener\n")

        time.sleep(2)

        with open(OUTPUT_FILE, 'a', encoding='utf-8') as data_file:
            start_time = time.time()

            while True:
                if ((time.time() - start_time) >= READING_TIME):
                    print("\nTiempo de captura completado.")
                    break

                if ser.in_waiting > 0:
                    data_line = ser.readline().decode('utf-8', errors='ignore').strip()

                    if data_line:
                        print(data_line)
                        data_file.write(data_line + '\n')
                        data_file.flush()
        
    except serial.SerialException as serial_error:
        print(f"Error de conexión serial: {serial_error}")
        print("\nVerifica:")
        print("1. Que el ESP32 esté conectado.")
        print("2. Que el puerto sea correcto.")
        print("3. Que no haya otro programa usando el puerto.")
        return False

    except KeyboardInterrupt:
        print("\n\nCaptura detenida por el usuario.")
        print(f"Datos guardados en: {OUTPUT_FILE}")

    finally:
        if 'ser' in locals() and ser.is_open:
            ser.close()
            print("Puerto serial cerrado")
    
    return True

if __name__ == "__main__":
    success = collect_data()
    
    if success or True:
        print("\n========== GENERANDO GRÁFICA ==========")
        plot_data(OUTPUT_FILE)