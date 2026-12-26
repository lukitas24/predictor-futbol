# FutureTable

Simulador de competiciones: elegís un torneo, un equipo y un puesto, y te dice qué chances tiene, qué
resultados le convienen, con cuántos puntos llega y si depende de sí mismo.

## Cómo levantarlo

Copiá `.env.example` como `.env`. La clave de football-data.org es opcional.

### Con Docker

```bash
docker compose up --build
```

La app queda en http://localhost:5173 y la documentación de la API en http://localhost:8000/docs.

### Sin Docker

```bash
cd backend
pip install -r requirements.txt
cd app
uvicorn main:app --port 8000
```

```bash
cd frontend
npm install
npm run dev
```

Para las respuestas exactas ("depende de sí mismo", "imposible") hace falta
[SWI-Prolog](https://www.swi-prolog.org/download/stable) con `swipl` en el PATH. Sin eso se usan cuentas más simples, que a veces no alcanzan para saber.

Si el backend está en otra dirección, indicala al frontend con la variable `VITE_API_URL`.

## Actualizar MNT

Se edita a mano `backend/prolog/datos_mnt.pl`; la app lo lee en cada consulta y nunca lo modifica. Por cada partido jugado:

1. borrá su línea `partido(...)`,
2. agregá `resultado(local, visitante, goles_local, goles_visitante).`,
3. actualizá `puntos`, `goles` y `estadisticas` de los dos equipos.

No hace falta ordenar la tabla. Los `resultado` ayudan a estimar mejor la fuerza de cada equipo.

## Cómo funciona

| Pregunta | Cómo se responde | Archivo |
|---|---|---|
| ¿Qué tan probable es? | Se estima ataque y defensa de cada equipo y se simulan 10.000 o 20.000 finales | `modelo.py`, `simulador.py` |
| ¿Es posible? ¿Depende de sí mismo? | Prolog, con restricciones sobre los puntos (CLP(FD)) | `prolog/cuentas.pl`, `logica.py` |
| ¿De dónde salen los partidos? | football-data.org si hay clave; si no, openfootball; si no, la última copia guardada | `fuentes.py` |
| ¿Y los torneos propios? | MNT, Mundial de clubes y Copa UNPSJB | `demos.py`, `prolog/datos_mnt.pl` |

Si dos equipos empatan en puntos, desempata por diferencia de gol y goles a favor. España e Italia usan primero
el resultado entre ellos.

## Tests y evaluación

```bash
cd backend
python -m pytest tests          # con Docker: ./manage test
python app/evaluar_modelo.py    # vuelve a medir el modelo con temporadas ya jugadas
```
