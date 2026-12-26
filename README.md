# Predictor de fútbol

Decime tu equipo y qué querés que logre, y te contesta qué chances tiene, qué resultados le convienen,
con cuántos puntos llega y si depende de sí mismo. Podés marcar resultados en la boleta y todo se recalcula.

## Cómo levantarlo

Hace falta un archivo `.env` en la raíz (copiá `.env.example`).

### Con Docker

```bash
docker compose up --build
```

La app queda en http://localhost:5173 y la documentación de la API en http://localhost:8000/docs.

### Sin Docker

Backend (Python 3.11 o más nuevo):

```bash
cd backend
pip install -r requirements.txt
cd app
uvicorn main:app --port 8000
```

Para las respuestas exactas ("depende de sí mismo", "es imposible") instalá
[SWI-Prolog](https://www.swi-prolog.org/download/stable) y fijate que `swipl` esté en el PATH.
Sin eso, el resto funciona igual.

Frontend, en otra terminal:

```bash
cd frontend
npm install
npm run dev
```

## Cómo funciona

| Pregunta | Quién responde | Archivo |
|---|---|---|
| ¿Qué tan probable es? | Se estima el ataque y la defensa de cada equipo y se simulan entre 10.000 y 20.000 finales | `modelo.py`, `simulador.py` |
| ¿Es posible? ¿Está asegurado? ¿Depende de sí mismo? | Prolog, con restricciones sobre los puntos (CLP(FD)) | `prolog/cuentas.pl`, `logica.py` |
| ¿De dónde salen los partidos? | football-data.org si hay clave, si no openfootball, si no la última copia guardada | `fuentes.py` |

`estado.py` arma la tabla en la fecha elegida, `torneos.py` define qué se juega en cada liga y `demos.py`
tiene el Mundial de Clubes y la Copa UNPSJB. La API está en `main.py`.

### Limitaciones

- Si dos equipos empatan en puntos, desempata por diferencia de gol y goles a favor. España e Italia usan
  primero el resultado entre ellos.
- Prolog trabaja con puntos: a igualdad, supone que la diferencia de gol puede caer para cualquiera.
- El modelo no sabe de lesiones, pases ni formaciones.

## Tests y evaluación

```bash
cd backend
python -m pytest tests          # con Docker: ./manage test
python app/evaluar_modelo.py    # vuelve a medir el modelo y actualiza evaluacion.json
```

Los parámetros se eligieron con las temporadas 2022-23 y 2023-24, y se midieron con 2024-25 y 2025-26.
