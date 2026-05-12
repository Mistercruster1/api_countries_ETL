# 🌦️ Weather Data Pipeline — Open-Meteo API → PostgreSQL

Pipeline de Data Engineering que extrae datos meteorológicos en tiempo real de 15 ciudades del mundo, los transforma y los carga en un **Data Warehouse PostgreSQL** con tablas raw y agregadas.

## 🏗️ Arquitectura

```
Open-Meteo API (free, no key)
        ↓ EXTRACT (Geocoding + Weather)
  Raw JSON — 15 ciudades
        ↓ TRANSFORM
  Limpieza, redondeo, eliminación de nulos
        ↓ LOAD
  ┌─────────────────────────────┐
  │  PostgreSQL Data Warehouse  │
  │  ├── raw_weather            │  ← datos por ciudad
  │  └── agg_weather_by_country │  ← agregados por país
  └─────────────────────────────┘
```

## 🚀 Cómo ejecutar

```bash
# Levanta PostgreSQL + corre el pipeline
docker-compose up --build

# Ver los datos cargados
docker exec -it dw_postgres psql -U admin -d datawarehouse -c "SELECT * FROM raw_weather ORDER BY temperature_c DESC;"

# Ver agregados por país
docker exec -it dw_postgres psql -U admin -d datawarehouse -c "SELECT * FROM agg_weather_by_country ORDER BY avg_temp_c DESC;"
```

## 📁 Estructura
```
.
├── src/
│   └── pipeline.py         # Pipeline ETL completo
├── Dockerfile
├── docker-compose.yml      # Orquesta PostgreSQL + pipeline
└── requirements.txt
```

## 📊 Tablas generadas

### `raw_weather`
| Columna | Tipo | Descripción |
|---------|------|-------------|
| city | VARCHAR | Nombre de la ciudad |
| country | VARCHAR | Código de país (ISO) |
| temperature_c | FLOAT | Temperatura en °C |
| humidity_pct | FLOAT | Humedad relativa % |
| wind_speed_kmh | FLOAT | Velocidad del viento km/h |
| loaded_at | TIMESTAMP | Timestamp de carga |

### `agg_weather_by_country`
Agregados por país: temperatura promedio, humedad promedio y cantidad de ciudades.

## 🧠 Conceptos de Data Engineering aplicados
- Pipeline ETL multi-step con separación clara de capas
- **Data Warehouse** real con PostgreSQL
- Tablas **raw** (datos crudos) + **agregadas** (marts analíticos)
- Patrón **full-refresh** con `TRUNCATE` + `INSERT`
- `execute_values` para inserciones eficientes (batch)
- **Healthcheck** en Docker para garantizar orden de arranque
- Variables de entorno para conexión — sin credenciales en código
- Volúmenes Docker para persistencia del estado
