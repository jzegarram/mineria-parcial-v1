# 📚 Guía Completa: Cómo Usar los 13 Endpoints de Feature Selection

**Última actualización:** 2026-05-27  
**Estado:** ✅ Todas las técnicas funcionales (13/13)

---

## 🚀 Inicio Rápido

### 1. Iniciar el servidor

```bash
cd /Users/jzegarram/mineria-parcial
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 2. Verificar que está corriendo

```bash
curl http://localhost:8000/health | jq .
```

Respuesta esperada:
```json
{
  "status": "healthy",
  "database": "connected",
  "api": "running",
  "version": "2.0.0"
}
```

---

## 📋 Formato de Solicitud (Request)

Todos los 13 endpoints tienen **exactamente la misma interfaz**:

### Request (multipart/form-data)

```bash
curl -X POST http://localhost:8000/api/techniques/{endpoint} \
  -F "file=@path/to/data.csv" \
  -F "target_column=nombre_columna_target" \
  -F "k=5"
```

### Parámetros

| Parámetro | Tipo | Requerido | Descripción | Ejemplo |
|-----------|------|-----------|-------------|---------|
| `file` | CSV | ✅ Sí | Dataset con features y target | `data.csv` |
| `target_column` | String | ✅ Sí | Nombre exacto de la columna target | `price`, `class`, `target` |
| `k` | Integer | ❌ No | Número de features a seleccionar (default: 10) | `5`, `10`, `15` |

### Validaciones

- **CSV**: Debe tener al menos 2 columnas (features + target)
- **target_column**: Debe existir en el CSV
- **k**: Debe ser ≥ 1 y ≤ número de features disponibles
- **Tipo de datos**: Automáticamente detectados y convertidos según la técnica

---

## 📊 Formato de Respuesta (Response)

Todos los endpoints retornan la **misma estructura JSON**:

```json
{
  "status": "success",
  "data": {
    "method": "lasso",
    "input_type": "numerical",
    "target_type": "numerical",
    "task_type": "regression",
    "selection_type": "embedded",
    "score_type": "coefficient",
    "ranking": [
      {
        "rank": 1,
        "feature": "feature_1",
        "raw_score": -0.82,
        "normalized_score": 0.82,
        "selected": true
      },
      {
        "rank": 2,
        "feature": "feature_2",
        "raw_score": 0.65,
        "normalized_score": 0.65,
        "selected": true
      },
      {
        "rank": 3,
        "feature": "feature_3",
        "raw_score": 0.12,
        "normalized_score": 0.12,
        "selected": false
      }
    ],
    "selected_features": ["feature_1", "feature_2"],
    "reduced_dataset_columns": ["feature_1", "feature_2", "target"],
    "metadata": {
      "execution_time_ms": 15.3,
      "warnings": []
    }
  },
  "execution_details": {
    "technique": "lasso",
    "k": 2,
    "num_features": 10,
    "num_selected": 2
  }
}
```

### Campos principales

- **`ranking`**: Lista completa de todas las features, ordenadas por importancia
  - `rank`: Posición (1 = más importante)
  - `raw_score`: Score sin normalizar (preserva signo en LASSO/Pearson)
  - `normalized_score`: Score en rango [0, 1]
  - `selected`: True si está en top-k features

- **`selected_features`**: Lista de features seleccionadas (top-k)

- **`reduced_dataset_columns`**: Las features seleccionadas + target (para crear dataset reducido)

- **`input_type`**: El tipo de entrada detectado
  - `numerical`: Solo números
  - `categorical`: Solo categorías
  - `mixed`: Combinación de ambos

- **`task_type`**: El tipo de tarea inferido
  - `regression`: Predecir valores numéricos
  - `classification`: Predecir categorías

---

## 🎯 Los 13 Endpoints

### 1️⃣ **LASSO** - Regresión con Regularización L1

**Mejor para:** Features numéricos → Target numérico, interpretabilidad

```bash
curl -X POST http://localhost:8000/api/techniques/lasso \
  -F "file=@housing.csv" \
  -F "target_column=price" \
  -F "k=5"
```

**Entrada:** Numérica → Numérica  
**Output:** Coeficientes con signo preservado  
**Ventaja:** Identificar features con correlación positiva/negativa

---

### 2️⃣ **RFE** - Eliminación Recursiva de Características

**Mejor para:** Estabilidad en selección iterativa

```bash
curl -X POST http://localhost:8000/api/techniques/rfe \
  -F "file=@data.csv" \
  -F "target_column=target" \
  -F "k=5" \
  -F "task_type=regression"
```

**Entrada:** Numérica → Numérica o Categórica  
**Output:** Ranking de features (1=mejor, n=peor)  
**Ventaja:** Elimina iterativamente features menos importantes

---

### 3️⃣ **Decision Trees (Numeric)**

**Mejor para:** Features numéricos, relaciones no-lineales

```bash
curl -X POST http://localhost:8000/api/techniques/decision-trees-numeric \
  -F "file=@numeric_data.csv" \
  -F "target_column=price" \
  -F "k=5"
```

**Entrada:** Numérica → Numérica  
**Output:** Importancia de features  
**Ventaja:** Captura relaciones no-lineales

---

### 4️⃣ **Decision Trees (Classifier)**

**Mejor para:** Clasificación con features numéricos

```bash
curl -X POST http://localhost:8000/api/techniques/decision-trees-classifier \
  -F "file=@classification_data.csv" \
  -F "target_column=class" \
  -F "k=5"
```

**Entrada:** Numérica/Mixto → Categórico  
**Output:** Importancia de features  
**Ventaja:** Rápido, interpretable para clasificación

---

### 5️⃣ **Random Forest (Classifier)**

**Mejor para:** Robustez, reducción de overfitting

```bash
curl -X POST http://localhost:8000/api/techniques/random-forest-classifier \
  -F "file=@data.csv" \
  -F "target_column=target" \
  -F "k=5"
```

**Entrada:** Numérica/Mixto → Categórico  
**Output:** Importancia promediada de múltiples árboles  
**Ventaja:** Más robusto que un solo árbol

---

### 6️⃣ **XGBoost (Classifier)**

**Mejor para:** Alta precisión en competencias

```bash
curl -X POST http://localhost:8000/api/techniques/xgboost-classifier \
  -F "file=@data.csv" \
  -F "target_column=class" \
  -F "k=5"
```

**Entrada:** Numérica → Categórico  
**Output:** Gain, Coverage, Frequency de features  
**Ventaja:** State-of-the-art en competencias ML

---

### 7️⃣ **Mutual Information (Numeric)**

**Mejor para:** Detectar dependencias no-lineales

```bash
curl -X POST http://localhost:8000/api/techniques/mutual-information-classifier \
  -F "file=@data.csv" \
  -F "target_column=target" \
  -F "k=5"
```

**Entrada:** Numérica/Mixto → Categórico  
**Output:** MI scores (bits de información)  
**Ventaja:** Captura relaciones más allá de correlación lineal

---

### 8️⃣ **Mutual Information (Categorical)**

**Mejor para:** Features categóricas puras

```bash
curl -X POST http://localhost:8000/api/techniques/mutual-information-classifier-cat \
  -F "file=@categorical_data.csv" \
  -F "target_column=class" \
  -F "k=5"
```

**Entrada:** Categórico → Categórico  
**Output:** MI scores  
**Ventaja:** Optimal para datos categóricos

---

### 9️⃣ **CatBoost (Classifier)**

**Mejor para:** Features categóricas sin pre-encoding ⚠️

```bash
curl -X POST http://localhost:8000/api/techniques/catboost-classifier \
  -F "file=@mixed_data.csv" \
  -F "target_column=target" \
  -F "k=5"
```

**Entrada:** Mixto → Categórico  
**Output:** Importancia de features  
**Ventaja:** Maneja automáticamente features categóricas  
**Requisito:** `pip install catboost` ✅ (Ya instalado)

---

### 🔟 **Target Encoding + Pearson**

**Mejor para:** Features categóricas → target numérico

```bash
curl -X POST http://localhost:8000/api/techniques/target-encoding-pearson \
  -F "file=@categorical_target_numeric.csv" \
  -F "target_column=price" \
  -F "k=5"
```

**Entrada:** Categórico → Numérico  
**Output:** Correlación Pearson post-encoding  
**Ventaja:** Convierte categóricas a numéricas inteligentemente

---

### 1️⃣1️⃣ **Decision Trees (Regressor - Categorical)**

**Mejor para:** Features categóricas, regresión

```bash
curl -X POST http://localhost:8000/api/techniques/decision-trees-regressor-cat \
  -F "file=@categorical_data.csv" \
  -F "target_column=price" \
  -F "k=5"
```

**Entrada:** Categórico → Numérico  
**Output:** Importancia de features  
**Ventaja:** Específico para categóricas en regresión

---

### 1️⃣2️⃣ **ReliefF** - Relevancia Basada en Distancia

**Mejor para:** Interacciones complejas entre features ⚠️

```bash
curl -X POST http://localhost:8000/api/techniques/relieff \
  -F "file=@categorical_data.csv" \
  -F "target_column=class" \
  -F "k=5"
```

**Entrada:** Categórico → Categórico  
**Output:** ReliefF scores  
**Ventaja:** Detecta interacciones que otros métodos pierden  
**Requisito:** `pip install scikit-rebate` ✅ (Ya instalado)

---

### 1️⃣3️⃣ **Random Forest (Categorical)**

**Mejor para:** Datos categóricas puros, clasificación

```bash
curl -X POST http://localhost:8000/api/techniques/random-forest-classifier-cat \
  -F "file=@categorical_data.csv" \
  -F "target_column=class" \
  -F "k=5"
```

**Entrada:** Categórico → Categórico  
**Output:** Importancia RF  
**Ventaja:** Robusto para features categóricas

---

## 💻 Ejemplos de Uso Completos

### Ejemplo 1: Python con requests

```python
import requests
import json

def analizar_features(endpoint, csv_path, target_col, k=5):
    """Analizar features con una técnica específica"""
    
    url = f"http://localhost:8000/api/techniques/{endpoint}"
    
    with open(csv_path, 'rb') as f:
        files = {'file': f}
        data = {
            'target_column': target_col,
            'k': k
        }
        
        response = requests.post(url, files=files, data=data)
    
    return response.json()

# Uso
resultado = analizar_features('lasso', 'data.csv', 'price', k=5)

print(f"Status: {resultado['status']}")
print(f"Método: {resultado['data']['method']}")
print(f"Features seleccionadas: {resultado['data']['selected_features']}")
print(f"Tiempo ejecución: {resultado['data']['metadata']['execution_time_ms']}ms")

# Ver ranking completo
for item in resultado['data']['ranking']:
    print(f"  {item['rank']}. {item['feature']}: {item['normalized_score']:.3f}")
```

---

### Ejemplo 2: JavaScript/Fetch API

```javascript
async function analizarFeatures(endpoint, file, targetColumn, k = 5) {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('target_column', targetColumn);
  formData.append('k', k);
  
  const response = await fetch(
    `http://localhost:8000/api/techniques/${endpoint}`,
    {
      method: 'POST',
      body: formData
    }
  );
  
  return await response.json();
}

// Uso
document.getElementById('csvFile').addEventListener('change', async (e) => {
  const archivo = e.target.files[0];
  const resultado = await analizarFeatures('random-forest-classifier', archivo, 'target', 5);
  
  console.log('Features seleccionadas:', resultado.data.selected_features);
  console.log('Tiempo:', resultado.data.metadata.execution_time_ms, 'ms');
});
```

---

### Ejemplo 3: cURL con archivo local

```bash
# Crear un CSV de ejemplo
cat > datos.csv << 'EOF'
feature_1,feature_2,feature_3,feature_4,target
1.2,2.3,3.4,4.5,10.5
2.1,3.2,4.3,5.4,20.3
3.0,4.1,5.2,6.3,15.8
4.5,5.6,6.7,7.8,25.1
5.2,6.3,7.4,8.5,30.2
EOF

# Ejecutar análisis con LASSO
curl -X POST http://localhost:8000/api/techniques/lasso \
  -F "file=@datos.csv" \
  -F "target_column=target" \
  -F "k=2" | jq .

# Extraer solo las features seleccionadas
curl -s -X POST http://localhost:8000/api/techniques/lasso \
  -F "file=@datos.csv" \
  -F "target_column=target" \
  -F "k=2" | jq '.data.selected_features'
```

---

## 🎓 Guía: Cuál Técnica Usar

### Si tienes **Features Numéricos** → **Target Numérico** (Regresión)

| Situación | Técnica Recomendada | Razón |
|-----------|-------------------|-------|
| Quieres interpretabilidad | LASSO | Preserva signo, coefficients claros |
| Quieres estabilidad | RFE | Eliminación iterativa robusta |
| Datos complejos/no-lineales | Decision Trees (Numeric) | Captura relaciones no-lineales |
| Quieres explorar interacciones | ReliefF | (Si features son categóricas) |

### Si tienes **Features Numéricos** → **Target Categórico** (Clasificación)

| Situación | Técnica Recomendada | Razón |
|-----------|-------------------|-------|
| Dataset pequeño | Decision Trees (Classifier) | Rápido y simple |
| Dataset grande | Random Forest (Classifier) | Evita overfitting |
| Necesitas máxima precisión | XGBoost (Classifier) | State-of-the-art |
| Datos con dependencias | Mutual Information | Detecta no-linearidades |

### Si tienes **Features Categóricas** → **Target Numérico** (Regresión)

| Situación | Técnica Recomendada | Razón |
|-----------|-------------------|-------|
| Features categóricas puras | Target Encoding + Pearson | Convierte intelligentemente |
| Relaciones complejas | Decision Trees (Regressor-Cat) | Maneja directamente categóricas |

### Si tienes **Features Categóricas** → **Target Categórico** (Clasificación)

| Situación | Técnica Recomendada | Razón |
|-----------|-------------------|-------|
| Sin pre-procesamiento | CatBoost (Classifier) | Maneja categorías automáticamente |
| Interacciones complejas | ReliefF | Detecta dependencias no-obvias |
| Clasificación estándar | Random Forest (Categorical) | Robusto y confiable |
| Información teórica | Mutual Information (Categorical) | Basado en teoría de información |

---

## ⚙️ Manejo de Errores

### Error: "Column 'XXX' not found in CSV"

**Problema:** El nombre de `target_column` no existe  
**Solución:** Verifica los nombres exactos de columnas en tu CSV

```bash
# Ver headers del CSV
head -1 datos.csv
```

### Error: "CatBoost not installed"

**Problema:** CatBoost no está instalado  
**Solución:** Ya está instalado, pero si falla:

```bash
pip install catboost
```

### Error: "ReliefF requires 'scikit-rebate' package"

**Problema:** scikit-rebate (skrebate) no está instalado  
**Solución:** Ya está instalado, pero si falla:

```bash
pip install scikit-rebate
```

### Error: "k must be <= number of features"

**Problema:** Pidiste más features de las disponibles  
**Solución:** Reduce k o aumenta features en el CSV

```bash
# En lugar de k=20
# Usa k=10 si solo tienes 15 features
curl -X POST http://localhost:8000/api/techniques/lasso \
  -F "file=@datos.csv" \
  -F "target_column=target" \
  -F "k=10"  # Ajusta aquí
```

---

## 📈 Casos de Uso Reales

### Caso 1: Predicción de Precio de Viviendas

```bash
# Dataset: houses.csv (features numéricos, price numérico)
# Problema: Demasiadas features, queremos los más relevantes

curl -X POST http://localhost:8000/api/techniques/lasso \
  -F "file=@houses.csv" \
  -F "target_column=price" \
  -F "k=10"

# Resultado: Top 10 features correlacionadas con price
# Usar para: Entrenar modelo más simple y rápido
```

### Caso 2: Clasificación de Clientes (Churn)

```bash
# Dataset: customers.csv (features mixtos, churn categórico)
# Problema: 50+ features, quiero los 20 más importantes

curl -X POST http://localhost:8000/api/techniques/random-forest-classifier \
  -F "file=@customers.csv" \
  -F "target_column=churn" \
  -F "k=20"

# Resultado: Top 20 features que predicen churn
# Usar para: Enfocarse en drivers reales del churn
```

### Caso 3: Análisis de Datos Categóricas

```bash
# Dataset: productos.csv (todas las features categóricas, categoría objetivo)
# Problema: Entender qué atributos más definen la categoría

curl -X POST http://localhost:8000/api/techniques/relieff \
  -F "file=@productos.csv" \
  -F "target_column=categoria" \
  -F "k=8"

# Resultado: Atributos que más importan en interacción
# Usar para: Entender lógica de categorización
```

---

## 🔗 Flujo Recomendado

1. **Exploración inicial**
   ```bash
   # Usa RFE para overview general
   curl -X POST http://localhost:8000/api/techniques/rfe \
     -F "file=@datos.csv" \
     -F "target_column=target" \
     -F "k=15"
   ```

2. **Validación de importancia**
   ```bash
   # Usa Random Forest para confirmar
   curl -X POST http://localhost:8000/api/techniques/random-forest-classifier \
     -F "file=@datos.csv" \
     -F "target_column=target" \
     -F "k=15"
   ```

3. **Interpretación**
   ```bash
   # Usa LASSO para entender dirección
   curl -X POST http://localhost:8000/api/techniques/lasso \
     -F "file=@datos.csv" \
     -F "target_column=target" \
     -F "k=15"
   ```

4. **Creación de dataset reducido**
   ```python
   # Extraer reduced_dataset_columns y filtrar CSV
   features_a_usar = resultado['data']['reduced_dataset_columns']
   df_reducido = df[features_a_usar]
   df_reducido.to_csv('datos_reducidos.csv', index=False)
   ```

---

## 📞 Soporte Rápido

| Problema | Solución |
|----------|----------|
| Servidor no responde | `curl http://localhost:8000/health` |
| Features no seleccionadas | Aumenta `k` o verifica CSV |
| Respuesta lenta | Reduce k o tamaño del CSV |
| Error de tipo de datos | API detecta automáticamente, pero verifica tipos en CSV |

---

**¡Listo para usar! Selecciona una técnica y comienza a analizar features.** 🚀
