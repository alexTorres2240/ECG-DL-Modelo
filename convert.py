import tensorflow as tf

def keras_to_tflite(model_path, tflite_path):
    """
    Convierte un modelo Keras (.keras) a TFLite (.tflite) sin optimizaciones.
    
    Args:
        model_path (str): Ruta del archivo .keras
        tflite_path (str): Ruta donde se guardará el .tflite
    """
    # Cargar el modelo Keras
    model = tf.keras.models.load_model(model_path)
    
    # Crear el convertidor TFLite
    converter = tf.lite.TFLiteConverter.from_keras_model(model)
    
    # Sin optimizaciones ni quantization
    # Esto evita problemas de "hybrid models" o representative dataset
    tflite_model = converter.convert()
    
    # Guardar el modelo TFLite
    with open(tflite_path, "wb") as f:
        f.write(tflite_model)
    
    print(f"Modelo convertido a TFLite y guardado en: {tflite_path}")

# Ejemplo de uso
keras_to_tflite("best_cnn.keras", "best_cnn.tflite")
