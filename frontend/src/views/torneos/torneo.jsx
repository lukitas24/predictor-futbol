import React, { useEffect, useMemo, useRef, useState } from "react";
import TorneosView from "./torneoView";
import {
  getLeagues, getStandings, getFixtures,
  predecir_simple, predecir_goles, getCuentas, getMedicion,
} from "./torneo.service.js";

const year = String(new Date().getFullYear());
const norm = (s = "") => String(s).normalize("NFD").replace(/[\u0300-\u036f]/g, "")
  .trim().toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_|_$/g, "");

export default function Torneos() {
  const [tournaments, setTournaments] = useState([]);
  const [selectedTournament, setSelectedTournament] = useState(null);
  const [selectedSeason, setSelectedSeason] = useState(year);
  const [fixtures, setFixtures] = useState([]);
  const [activeMatchday, setActiveMatchday] = useState(null);
  const [selectedTeam, setSelectedTeam] = useState(null);
  const [minPos, setMinPos] = useState("");
  const [maxPos, setMaxPos] = useState("");
  const [numFechas, setNumFechas] = useState("1");
  const [modoPrediccion, setModoPrediccion] = useState("simple");
  const [prediccionResultado, setPrediccionResultado] = useState([]);
  const [prediccionInfo, setPrediccionInfo] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [escenarioIndex, setEscenarioIndex] = useState(0);
  const [aviso, setAviso] = useState(null);
  const [pregunta, setPregunta] = useState(null); // lo último que se calculó
  const [analisis, setAnalisis] = useState(null);
  const [cuentas, setCuentas] = useState(null);
  const [marcas, setMarcas] = useState({});
  const [medicion, setMedicion] = useState(null);
  const turno = useRef(0); // descarta respuestas de pedidos viejos

  const seasons = useMemo(() => {
    if (selectedTournament?.seasons) return selectedTournament.seasons.map(String);
    const base = Array.from({ length: 5 }, (_, i) => String(Number(year) - i));
    return [...new Set([String(selectedTournament?.season ?? year), ...base])];
  }, [selectedTournament?.season, selectedTournament?.seasons]);

  const getPositionColor = (pos) => {
    if (pos <= 4) return "text-green-600 bg-green-50";
    if (pos <= 6) return "text-blue-600 bg-blue-50";
    if (pos <= 8) return "text-orange-600 bg-orange-50";
    return "text-gray-600 bg-gray-50";
  };

  useEffect(() => {
    let active = true;
    getLeagues()
      .then((leagues) => {
        if (!active) return;
        setTournaments(leagues.map((l) => ({
          ...l, id: String(l.id), season: String(l.season ?? year), teams: [],
        })));
      })
      .catch((e) => active && setError(e.message));
    getMedicion().then((m) => active && setMedicion(m)).catch(() => {});
    return () => { active = false; };
  }, []);

  const olvidarPrediccion = () => {
    turno.current += 1;
    setPrediccionResultado([]);
    setPrediccionInfo("");
    setPregunta(null);
    setAnalisis(null);
    setCuentas(null);
    setMarcas({});
    setEscenarioIndex(0);
  };

  const seleccionarEquipo = (equipo) => {
    if (equipo?.team_normalized !== selectedTeam?.team_normalized) olvidarPrediccion();
    setSelectedTeam(equipo);
  };

  const seleccionarTorneo = (torneo) => {
    olvidarPrediccion();
    setAviso(null);
    setSelectedTournament(torneo ? { ...torneo, teams: [] } : null);
    setSelectedSeason(String(torneo?.season ?? year));
    setSelectedTeam(null);
    setFixtures([]);
    setActiveMatchday(null);
    setError("");
    setModoPrediccion(torneo?.id === "9999" ? "goles" : "simple");
  };

  // Solo se carga si cambian torneo o temporada. No depende de `selectedTournament`
  // entero, evitando el bucle fetch -> setState -> fetch.
  useEffect(() => {
    if (!selectedTournament?.id) return;
    const id = selectedTournament.id;
    let active = true;
    setLoading(true);
    setError("");
    Promise.allSettled([getStandings(id, selectedSeason), getFixtures(id, selectedSeason)])
      .then(([tablaResp, fixtureResp]) => {
        if (!active) return;
        const errores = [];
        if (tablaResp.status === "fulfilled") {
          const standings = tablaResp.value;
          const teams = standings.group_stage ? standings.groups : standings.tabla;
          setAviso(standings.aviso ?? null);
          if (!teams) errores.push("La tabla llegó con un formato inválido.");
          else setSelectedTournament((prev) => prev?.id === id ? {
            ...prev, teams, group_stage: standings.group_stage, season: selectedSeason,
          } : prev);
        } else errores.push(`Tabla: ${tablaResp.reason.message}`);
        if (fixtureResp.status === "fulfilled" && Array.isArray(fixtureResp.value)) {
          const partidos = fixtureResp.value;
          setFixtures(partidos);
          const fechas = [...new Set(partidos.map((p) => p.matchday).filter((v) => v != null))]
            .sort((a, b) => Number(a) - Number(b));
          setActiveMatchday(fechas.length ? fechas[0] : null);
        } else {
          setFixtures([]);
          setActiveMatchday(null);
          errores.push(`Partidos: ${fixtureResp.status === "rejected"
            ? fixtureResp.reason.message : "Formato inválido"}`);
        }
        if (errores.length) setError(errores.join(" | "));
        setSelectedTeam(null);
        olvidarPrediccion();
      })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [selectedTournament?.id, selectedSeason]);

  const findLogo = (teamName) => {
    if (!selectedTournament?.teams) return null;
    const equipos = Array.isArray(selectedTournament.teams)
      ? selectedTournament.teams : Object.values(selectedTournament.teams).flat();
    return equipos.find((t) => norm(t.team_normalized) === norm(teamName) || norm(t.team) === norm(teamName))?.logo ?? null;
  };

  // Calcula chances, ejemplos y cuentas. `fijados` son los resultados que marcó el usuario.
  const calcular = async (q, fijados) => {
    const mio = ++turno.current;
    const vigente = () => mio === turno.current;
    setPregunta(q);
    setMarcas(fijados);
    setCuentas(null);
    setError("");
    setLoading(true);
    const datos = [q.id, q.equipo.team_normalized, q.min, q.max, q.fechas, q.season, fijados];
    getCuentas(...datos)
      .then((c) => vigente() && setCuentas(c))
      .catch(() => vigente() && setCuentas({ disponible: false }));
    try {
      const data = await (q.modo === "goles" ? predecir_goles : predecir_simple)(...datos);
      if (!vigente()) return;
      setPrediccionResultado(Array.isArray(data.resultados) ? data.resultados : []);
      setPrediccionInfo(data.mensaje || "");
      setAnalisis(data.analisis ?? null);
      setEscenarioIndex(0);
    } catch (e) {
      if (vigente()) setError(e.message);
    } finally {
      if (vigente()) setLoading(false);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!selectedTeam || !selectedTournament) return;
    const min = Number(minPos), max = Number(maxPos), fechas = Number(numFechas);
    if (![min, max, fechas].every(Number.isInteger) || min < 1 || max < min || fechas < 1) {
      setError("Indicá posiciones y fechas válidas. El puesto más alto es el número más chico.");
      return;
    }
    calcular({
      id: selectedTournament.id, equipo: selectedTeam, min, max, fechas,
      season: selectedSeason, modo: modoPrediccion,
    }, {});
  };

  const marcar = (id, resultado) => {
    const nuevas = { ...marcas };
    if (resultado) nuevas[id] = resultado;
    else delete nuevas[id];
    calcular(pregunta, nuevas);
  };

  const setObjetivo = (puesto) => {
    setMinPos(String(puesto));
    setMaxPos(String(puesto));
    calcular({ ...pregunta, min: puesto, max: puesto }, marcas);
  };

  // El modelo se midió con las ligas europeas; en los torneos propios no se puede afirmar lo mismo.
  const cerca = medicion?.calibracion_partidos.reduce((a, b) =>
    Math.abs(b.dijo - 0.65) < Math.abs(a.dijo - 0.65) ? b : a);
  const textoMedicion = cerca && Number(selectedTournament?.id) < 9000
    ? ` Medido con ${medicion.partidos.toLocaleString("es-AR")} partidos ya jugados: cuando le dio ${
      Math.round(cerca.dijo * 100)}% a un resultado, pasó el ${Math.round(cerca.paso * 100)}% de las veces.`
    : " En torneos con pocos partidos jugados, tomá los porcentajes como una orientación.";

  const isGroupStage = selectedTournament?.group_stage === true;
  const grupoDelEquipo = isGroupStage && selectedTeam && selectedTournament?.teams
    ? Object.entries(selectedTournament.teams).find(([, equipos]) =>
      equipos.some((e) => e.team_normalized === selectedTeam.team_normalized)) ?? null
    : null;
  const tablaSimulada = prediccionResultado?.[escenarioIndex]?.ranking ?? [];
  const tablaGrupo = grupoDelEquipo
    ? tablaSimulada.filter((e) => grupoDelEquipo[1].some(
        (original) => original.team_normalized === (e.team_normalized || e.equipo)))
    : tablaSimulada;

  return (
    <TorneosView
      tournaments={tournaments}
      selectedTournament={selectedTournament}
      setSelectedTournament={seleccionarTorneo}
      getPositionColor={getPositionColor}
      seasons={seasons}
      selectedSeason={selectedSeason}
      setSelectedSeason={setSelectedSeason}
      fixtures={fixtures}
      activeMatchday={activeMatchday}
      setActiveMatchday={setActiveMatchday}
      findLogo={findLogo}
      selectedTeam={selectedTeam}
      setSelectedTeam={seleccionarEquipo}
      handleSubmit={handleSubmit}
      minPos={minPos} setMinPos={setMinPos}
      maxPos={maxPos} setMaxPos={setMaxPos}
      numFechas={numFechas} setNumFechas={setNumFechas}
      prediccionResultado={prediccionResultado}
      escenarioIndex={escenarioIndex} setEscenarioIndex={setEscenarioIndex}
      tablaSimulada={tablaSimulada}
      grupoDelEquipo={grupoDelEquipo}
      tablaGrupo={tablaGrupo}
      modoPrediccion={modoPrediccion} setModoPrediccion={setModoPrediccion}
      error={error} loading={loading} prediccionInfo={prediccionInfo}
      aviso={aviso}
      analisis={pregunta && {
        datos: analisis, cuentas, equipo: pregunta.equipo, min: pregunta.min, max: pregunta.max,
        marcar, limpiar: () => calcular(pregunta, {}), setObjetivo, recalculando: loading, medicion: textoMedicion,
      }}
    />
  );
}