import { useState } from "react";
import {
  Activity,
  BarChart3,
  Crosshair,
  Gauge,
  Info,
  LifeBuoy,
  Lock,
  RotateCcw,
  ShieldCheck,
  XCircle,
} from "lucide-react";

import Escudo from "./Escudo";
import "./analisis.css";

const porciento = (x) => {
  if (x == null) return "—";
  if (x === 0 || x === 1) return `${x * 100}%`;
  if (x < 0.001) return "<0,1%";
  if (x > 0.999) return ">99,9%";
  const n = x * 100;
  return `${n < 10 || n > 99 ? n.toFixed(1).replace(".", ",") : Math.round(n)}%`;
};

const redondo = (x) => `${Math.round(x * 100)}%`;

const enPuestos = (min, max) =>
  min === max ? `${min}.º` : `entre el ${min}.º y el ${max}.º`;

/** Pasa a palabras lo que demostró Prolog. */
function veredicto(cuentas, { equipo, min, enJuego, conMarcas }) {
  if (!cuentas) return [Gauge, "Haciendo las cuentas…", "Buscando si depende de sí mismo."];
  if (!cuentas.disponible) return null;
  const segun = conMarcas ? "Con los resultados que marcaste. " : "";

  if (cuentas.posible === false)
    return [XCircle, "Imposible", `${segun}${min === 1
      ? "Ni ganando todo le alcanzan los puntos."
      : "Ningún resultado lo deja en ese puesto."}`];
  if (cuentas.asegurado)
    return [Lock, "Ya está definido", `${segun}Pase lo que pase en esos partidos, queda ahí.`];
  if (min > 1)
    return [Gauge, "Todavía está abierto", `${segun}Hay resultados que lo dejan ahí y otros que no.`];
  if (cuentas.depende) {
    const n = cuentas.asegura_con;
    return [ShieldCheck, `${equipo} depende de sí mismo`,
      `${segun}Si gana todo lo suyo, no tiene que mirar a nadie.${n && n <= enJuego
        ? ` Con ${n} de los ${enJuego} puntos en juego se lo asegura.` : ""}`];
  }
  if (cuentas.depende === false)
    return [LifeBuoy, `${equipo} necesita ayuda`,
      `${segun}Aunque gane todo, tiene que esperar otros resultados.`];
  return [Gauge, "Es posible",
    `${segun}Hay demasiadas combinaciones para saber si depende de sí mismo.`];
}

function PartidoClave({ p, marcar, findLogo, equipo }) {
  const opciones = [
    ["L", "LOCAL", `Gana ${p.local_nombre}`],
    ["E", "EMPATE", "Empatan"],
    ["V", "VISITA", `Gana ${p.visitante_nombre}`],
  ];
  const mejor = p.conviene && opciones.find(([r]) => r === p.conviene);
  const chance = p.conviene && p.chances["LEV".indexOf(p.conviene)];

  return (
    <li className={`ft-key-card ${p.marca ? "marked" : ""}`}>
      <div className="ft-key-teams">
        <span className={p.local === equipo ? "own" : ""}>
          <Escudo src={findLogo?.(p.local)} nombre={p.local_nombre} className="ft-key-crest" />
          {p.local_nombre}
        </span>
        <b>VS</b>
        <span className={p.visitante === equipo ? "own" : ""}>
          {p.visitante_nombre}
          <Escudo src={findLogo?.(p.visitante)} nombre={p.visitante_nombre} className="ft-key-crest" />
        </span>
      </div>

      <div className="ft-key-options" role="group" aria-label={`${p.local_nombre} contra ${p.visitante_nombre}`}>
        {opciones.map(([r, corto, largo], i) => (
          <button
            type="button"
            key={r}
            className={`${p.marca === r ? "active" : ""} ${!p.marca && p.conviene === r ? "best" : ""}`}
            aria-pressed={p.marca === r}
            aria-label={`${largo}, ${redondo(p.prob[i])}`}
            onClick={() => marcar(p.id, p.marca === r ? null : r)}
          >
            <small>{corto}</small>
            {redondo(p.prob[i])}
          </button>
        ))}
      </div>

      <p>
        {p.marca
          ? "Marcado por vos. Tocalo de nuevo para soltarlo."
          : mejor && <>Le conviene: <strong>{mejor[2]}</strong>. Las chances pasan a {porciento(chance)}.</>}
      </p>
    </li>
  );
}

function PuntosNecesarios({ puntos, actuales }) {
  if (puntos.length < 2) return null;
  const sube = puntos.at(-1).chance >= puntos[0].chance;
  const primero = puntos[0].puntos;
  const barras = Array.from({ length: puntos.at(-1).puntos - primero + 1 }, (_, i) =>
    puntos.find((p) => p.puntos === primero + i) ?? { puntos: primero + i });
  const llega = (x) => (sube ? puntos.find((p) => p.chance >= x)
    : [...puntos].reverse().find((p) => p.chance >= x));
  const casi = llega(0.9);
  const mitad = llega(0.5);
  const cada = Math.ceil(barras.length / 14);

  return (
    <>
      <div className="ft-results-head ft-results-head-table">
        <span><BarChart3 size={17} />CON CUÁNTOS PUNTOS LLEGA</span>
        <span>HOY TIENE {actuales}</span>
      </div>
      <p className="ft-analysis-text">
        {casi
          ? <>Con <strong>{casi.puntos} puntos</strong>{sube ? " o más" : " o menos"} es casi un hecho: {porciento(casi.chance)}.{" "}
            {mitad.puntos !== casi.puntos && <>Con {mitad.puntos} tiene {porciento(mitad.chance)}.</>}</>
          : mitad
            ? <>Con <strong>{mitad.puntos} puntos</strong> tiene {porciento(mitad.chance)}. Ningún total se lo deja casi seguro.</>
            : <>Ningún total alcanza el 50%: depende de lo que hagan los demás.</>}
      </p>
      <div className="ft-points-chart" role="img"
        aria-label={puntos.map((p) => `${p.puntos} puntos: ${porciento(p.chance)}`).join("; ")}>
        {barras.map((b, i) => (
          <div key={b.puntos} className="ft-points-col" title={b.chance == null ? `${b.puntos} puntos: casi nunca pasa`
            : `${b.puntos} puntos: ${porciento(b.chance)}. Termina con ese total el ${redondo(b.frecuencia)} de las veces.`}>
            <span className="ft-points-track">
              {b.chance != null && <span style={{ height: `${b.chance * 100}%` }} />}
            </span>
            <small>{i % cada === 0 ? b.puntos : ""}</small>
          </div>
        ))}
      </div>
    </>
  );
}

export default function Analisis({
  analisis, cuentas, equipo, min, max, marcar, limpiar, findLogo, setObjetivo, recalculando, medicion,
}) {
  const [todos, setTodos] = useState(false);
  if (!analisis) return null;

  const marcados = analisis.partidos.filter((p) => p.marca).length;
  const imposible = cuentas?.posible === false;
  // La simulación nunca llega a ver lo muy raro: 0 de 20.000 no es lo mismo que imposible.
  const chance = analisis.probabilidad === 0 && !imposible ? 0.0001
    : analisis.probabilidad === 1 && !cuentas?.asegurado ? 0.9999 : analisis.probabilidad;
  const lectura = veredicto(cuentas, {
    equipo: equipo.team, min, enJuego: analisis.en_juego, conMarcas: marcados > 0,
  });
  const Icono = lectura?.[0];
  const tope = Math.max(...analisis.posiciones);
  const mayor = analisis.posiciones.indexOf(tope);
  const visibles = analisis.partidos.slice(0, todos ? 60 : Math.max(6, marcados));

  return (
    <section className={`ft-panel ft-analysis ${recalculando ? "busy" : ""}`}>
      <div className="ft-panel-heading">
        <div>
          <div className="ft-kicker">PASO 03 / TUS CHANCES</div>
          <h2><Activity size={26} />¿Qué tan probable es?</h2>
          <p>Que {equipo.team} quede {enPuestos(min, max)}.</p>
        </div>
        <span className="ft-result-count">
          {analisis.simulaciones.toLocaleString("es-AR")} SIMULACIONES
        </span>
      </div>

      <div className="ft-analysis-grid">
        <div className="ft-chance">
          <strong aria-live="polite">{porciento(chance)}</strong>
          {analisis.sin_marcas != null && (
            <span>Sin tus resultados era {porciento(analisis.sin_marcas)}</span>
          )}
          {lectura && (
            <div className="ft-verdict">
              <Icono size={20} />
              <div>
                <b>{lectura[1]}</b>
                <p>{lectura[2]}</p>
              </div>
            </div>
          )}
        </div>

        <div className="ft-positions">
          <span className="ft-positions-title">EN QUÉ PUESTO PUEDE QUEDAR</span>
          <div className="ft-positions-chart">
            {analisis.posiciones.map((p, i) => {
              const puesto = i + 1;
              return (
                <button
                  type="button"
                  key={puesto}
                  className={`${puesto >= min && puesto <= max ? "in" : ""} ${puesto === analisis.actual ? "now" : ""}`}
                  title={`${puesto}.º: ${porciento(p)}`}
                  aria-label={`Puesto ${puesto}: ${porciento(p)}. Usar como objetivo`}
                  onClick={() => setObjetivo(puesto)}
                >
                  <span className="ft-positions-track">
                    <span style={{ height: `${(p / tope) * 100}%` }}>
                      {i === mayor && <em>{porciento(p)}</em>}
                    </span>
                  </span>
                  <small>{puesto}</small>
                </button>
              );
            })}
          </div>
          <p>Hoy está {analisis.actual}.º. Tocá una columna para calcular ese puesto.</p>
        </div>
      </div>

      {visibles.length > 0 && (
        <>
          <div className="ft-results-head ft-results-head-table">
            <span><Crosshair size={17} />PARTIDOS QUE DEFINEN</span>
            {marcados > 0 && (
              <button type="button" className="ft-clear" onClick={limpiar}>
                <RotateCcw size={13} />
                SOLTAR {marcados === 1 ? "1 RESULTADO" : `${marcados} RESULTADOS`}
              </button>
            )}
          </div>
          <p className="ft-analysis-text">Marcá un resultado y mirá cómo cambia todo.</p>
          <ul className="ft-key-grid">
            {visibles.map((p) => (
              <PartidoClave key={p.id} p={p} marcar={marcar} findLogo={findLogo} equipo={equipo.team_normalized} />
            ))}
          </ul>
          {analisis.partidos.length > 6 && (
            <button type="button" className="ft-load-more" onClick={() => setTodos(!todos)}>
              {todos ? "MOSTRAR MENOS PARTIDOS" : "MOSTRAR MÁS PARTIDOS"}
            </button>
          )}
        </>
      )}

      {!imposible && !cuentas?.asegurado && (
        <PuntosNecesarios puntos={analisis.puntos} actuales={equipo.points} />
      )}

      <div className="ft-hint">
        <Info size={16} />
        <span>
          El modelo estima ataque y defensa de cada equipo según sus goles. No sabe de lesiones ni ausencias.
          {medicion}
        </span>
      </div>
    </section>
  );
}
