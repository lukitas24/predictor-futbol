% ------------------------------------------------------------------
% Las cuentas: qué es posible, qué está asegurado y qué depende de uno
% ------------------------------------------------------------------
% Trabaja con puntos, que es lo que se puede demostrar con lógica. Si dos
% equipos terminan iguales, la diferencia de gol puede caer para cualquiera.
%
% Hechos que recibe (los escribe logica.py en un archivo temporal):
%   puntos(Equipo, Puntos).
%   partido(Id, Local, Visitante).
%   marcado(Id, Resultado).        Resultado: 0 local, 1 empate, 2 visitante
%   consulta(Equipo, PosMin, PosMax).
%
% Uso: swipl -q -g principal -t halt cuentas.pl -- hechos.pl
%
% En lugar de probar las 3^N combinaciones, cada partido es una variable con
% restricciones (CLP(FD)): Prolog descarta ramas enteras sin recorrerlas.

:- use_module(library(clpfd)).
:- use_module(library(time)).
:- dynamic puntos/2, partido/3, marcado/2, consulta/3.

% Segundos máximos por pregunta. Si no alcanza, responde "sin_respuesta".
limite(1.5).

principal :-
    current_prolog_flag(argv, Argv),
    last(Argv, Archivo),
    consult(Archivo),
    consulta(Eq, Min, Max),
    preguntar(posible(Eq, Min, Max, Camino), Posible),
    responder(posible, Posible),
    ( Posible == si -> mostrar_camino(Camino) ; true ),
    ( Posible == no ->
        responder(asegurado, no),
        responder(depende, no)
    ;   preguntar(puede_fallar(Eq, Min, Max, libre), Falla),
        contrario(Falla, Asegurado),
        responder(asegurado, Asegurado),
        depende_de_si(Eq, Min, Max, Asegurado)
    ).

% Depende de sí mismo: ganando todo lo que le queda sin marcar, cumple pase lo que pase.
depende_de_si(_, _, _, si) :- !, responder(depende, si).
depende_de_si(Eq, 1, Max, _) :- !,
    findall(P, suyo_marcado(Eq, P), Marcados),
    sum_list(Marcados, Fijos),
    findall(Id, (suyo(Eq, Id, _), \+ marcado(Id, _)), Libres),
    length(Libres, N),
    Todo is Fijos + 3 * N,
    preguntar(puede_fallar(Eq, 1, Max, suma(Todo)), Falla),
    contrario(Falla, Depende),
    responder(depende, Depende),
    ( Depende == si -> puntos_que_aseguran(Eq, Max, Fijos, N, Todo, Todo) ; true ).
depende_de_si(_, _, _, _) :- responder(depende, no_aplica).

% El menor puntaje que alcanza siempre, bajando de a un punto.
puntos_que_aseguran(Eq, Max, Fijos, N, X, Ultimo) :-
    X1 is X - 1,
    ( X1 =:= Fijos + 3 * N - 1, X1 > Fijos ->
        % Ganar todo menos un punto no existe: se saltea.
        puntos_que_aseguran(Eq, Max, Fijos, N, X1, Ultimo)
    ; X1 >= Fijos, preguntar(puede_fallar(Eq, 1, Max, suma(X1)), no) ->
        puntos_que_aseguran(Eq, Max, Fijos, N, X1, X1)
    ;   responder(asegura_con, Ultimo)
    ).

% Partidos de un equipo y de qué lado juega.
suyo(Eq, Id, local) :- partido(Id, Eq, _).
suyo(Eq, Id, visitante) :- partido(Id, _, Eq).

suyo_marcado(Eq, Puntos) :-
    suyo(Eq, Id, Lado),
    marcado(Id, R),
    ( R =:= 1 -> Puntos = 1
    ; R =:= 0, Lado == local -> Puntos = 3
    ; R =:= 2, Lado == visitante -> Puntos = 3
    ; Puntos = 0
    ).

% ------------------------------------------------------------------
% Preguntas
% ------------------------------------------------------------------

% Existe un desenlace en el que Eq termina entre Min y Max.
posible(Eq, Min, Max, Camino) :-
    plantear(Eq, Partidos, PEq, Rivales),
    cuantos(Rivales, PEq, arriba, Arriba),
    cuantos(Rivales, PEq, alcanzan, Alcanzan),
    Arriba + 1 #=< Max,
    Alcanzan + 1 #>= Min,
    ( Min =:= 1 -> Animo = favor ; Animo = parejo ),
    resolver(Eq, Animo, Partidos),
    findall(Id-R, member(p(Id, _, _, R), Partidos), Camino).

% Existe un desenlace en el que Eq NO termina entre Min y Max.
puede_fallar(Eq, _, Max, Suma) :-
    plantear(Eq, Partidos, PEq, Rivales),
    imponer(Suma, Eq, PEq),
    cuantos(Rivales, PEq, alcanzan, Alcanzan),
    Alcanzan + 1 #> Max,
    resolver(Eq, contra, Partidos).
puede_fallar(Eq, Min, _, Suma) :-
    Min > 1,
    plantear(Eq, Partidos, PEq, Rivales),
    imponer(Suma, Eq, PEq),
    cuantos(Rivales, PEq, arriba, Arriba),
    Arriba + 1 #< Min,
    resolver(Eq, favor, Partidos).

imponer(libre, _, _).
imponer(suma(S), Eq, PEq) :- puntos(Eq, P0), PEq #= P0 + S.

% ------------------------------------------------------------------
% Planteo del problema
% ------------------------------------------------------------------

plantear(Eq, Partidos, PEq, Rivales) :-
    findall(p(Id, L, V, _), partido(Id, L, V), Partidos),
    maplist(anotar, Partidos, Aportes),
    append(Aportes, Todos),
    total(Eq, Todos, PEq),
    findall(E, (puntos(E, _), E \== Eq), Otros),
    totales(Otros, Todos, Rivales).

% Sin lambda a propósito: >>/N copiaría las variables y rompería el planteo.
totales([], _, []).
totales([E | Es], Todos, [P | Ps]) :- total(E, Todos, P), totales(Es, Todos, Ps).

anotar(p(Id, L, V, R), [L-PL, V-PV]) :-
    tuples_in([[R, PL, PV]], [[0, 3, 0], [1, 1, 1], [2, 0, 3]]),
    ( marcado(Id, M) -> R = M ; true ).

total(E, Aportes, P) :-
    puntos(E, P0),
    findall_vars(E, Aportes, Suyos),
    sum([P0 | Suyos], #=, P).

% Como findall/3, pero sin copiar las variables.
findall_vars(_, [], []).
findall_vars(E, [X-P | T], R) :-
    ( X == E -> R = [P | R1] ; R = R1 ),
    findall_vars(E, T, R1).

cuantos(Rivales, PEq, Modo, Total) :-
    maplist(comparar(Modo, PEq), Rivales, Bs),
    sum(Bs, #=, Total).

comparar(arriba, PEq, P, B) :- B #<==> (P #> PEq).
comparar(alcanzan, PEq, P, B) :- B #<==> (P #>= PEq).

% ------------------------------------------------------------------
% Búsqueda: primero los partidos propios, después los de equipos de arriba
% ------------------------------------------------------------------

resolver(Eq, Animo, Partidos) :-
    map_list_to_pairs(prioridad(Eq), Partidos, Pares),
    keysort(Pares, Orden),
    pairs_values(Orden, Ordenados),
    maplist(probar(Eq, Animo), Ordenados).

prioridad(Eq, p(_, L, V, _), 0) :- ( L == Eq ; V == Eq ), !.
prioridad(_, p(_, L, V, _), K) :-
    puntos(L, A), puntos(V, B), K is 10000 - max(A, B).

probar(Eq, Animo, p(_, L, V, R)) :-
    preferencias(Eq, Animo, L, V, Valores),
    member(R, Valores).

preferencias(Eq, favor, Eq, _, [0, 1, 2]) :- !.
preferencias(Eq, favor, _, Eq, [2, 1, 0]) :- !.
preferencias(Eq, contra, Eq, _, [2, 1, 0]) :- !.
preferencias(Eq, contra, _, Eq, [0, 1, 2]) :- !.
preferencias(_, contra, L, V, Vs) :- !, mejor(L, V, [0, 2, 1], [2, 0, 1], Vs).
preferencias(_, favor, L, V, Vs) :- !, mejor(L, V, [2, 1, 0], [0, 1, 2], Vs).
preferencias(_, parejo, _, _, [1, 0, 2]).

mejor(L, V, SiL, SiV, Vs) :-
    puntos(L, A), puntos(V, B),
    ( A >= B -> Vs = SiL ; Vs = SiV ).

% ------------------------------------------------------------------
% Respuestas
% ------------------------------------------------------------------

preguntar(Objetivo, Respuesta) :-
    limite(S),
    catch(
        ( call_with_time_limit(S, once(Objetivo)) -> Respuesta = si ; Respuesta = no ),
        time_limit_exceeded,
        Respuesta = sin_respuesta).

contrario(si, no).
contrario(no, si).
contrario(sin_respuesta, sin_respuesta).

responder(Clave, Valor) :- format("~w ~w~n", [Clave, Valor]).

mostrar_camino(Camino) :-
    forall(member(Id-R, Camino), format("camino ~w ~w~n", [Id, R])).
