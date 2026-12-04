% TORNEO - ZONA INICIAL NUEVO (primavera 2026)
% Actualizado con las capturas de tabla, fixture e historial de La Corona.
% Se incluyen los resultados adicionales: La Corona 4-2 Camellos y Cervecero 3-2 La Corona.
% Los resultados de las capturas se consideran incluidos en la tabla, salvo esos dos adicionales.
% 22 equipos; hipótesis de todos contra todos a una rueda (21 PJ por equipo, 231 cruces).
% 137 cruces pendientes: 107 del listado original y 30 inferidos de los dos equipos nuevos.
% Los IDs 1..190 se conservan; los nuevos IDs 191..220 son asignados, NO fechas oficiales.
% La tabla visible no incluye completos a Depo Globales, Los pioneros, Cervecero y Almagro.
% Sus puntos, PJ, PG, PE, PP y diferencia se reconstruyen desde el archivo original
% y los resultados disponibles; no equivalen a una verificación de la tabla completa.
% No se inventan GF/GC para estos cuatro equipos; se dan límites inferiores separados.
% ruca_hue es el nombre interno original de Ruca hue nocheros.

% EQUIPOS (nombre interno = nombre de la tabla)
% ing = ING
% depo_globales = Depo Globales
% los_pioneros = Los pioneros
% cervecero = Cervecero
% almagro = Almagro
% el_rejunte = El rejunte
% katry = Katry
% depo_funebreros = Depo funebreros
% verdao = Verdao
% ruca_hue_juniors = Ruca hue juniors
% los_pumas = Los Pumas
% depo_mep = Depo mep
% instituto = Instituto
% los_elegidos = Los elegidos
% la_corona = La corona
% la_coruna = La Coruña
% ruca_hue = Ruca hue nocheros
% surland_fc = Surland FC
% depo_tercer_tiempo = Depo tercer tiempo
% depo_fv = Depo FV
% camellos = Camellos
% fc_dios = Fc dios

% PUNTOS
puntos(ing, 16).
puntos(depo_globales, 25). % reconstruido
puntos(los_pioneros, 24). % reconstruido
puntos(cervecero, 26). % reconstruido
puntos(almagro, 24). % reconstruido
puntos(el_rejunte, 15).
puntos(katry, 15).
puntos(depo_funebreros, 12).
puntos(verdao, 6).
puntos(ruca_hue_juniors, 17).
puntos(los_pumas, 10).
puntos(depo_mep, 9).
puntos(instituto, 3).
puntos(los_elegidos, 19).
puntos(la_corona, 10).
puntos(la_coruna, 3).
puntos(ruca_hue, 3).
puntos(surland_fc, 6).
puntos(depo_tercer_tiempo, 8).
puntos(depo_fv, 6).
puntos(camellos, 9).
puntos(fc_dios, 9).

% GOLES A FAVOR / GOLES EN CONTRA (confirmados)
goles(ing, 21, 18).
% goles(depo_globales, 31, 19). 
% goles(los_pioneros, 36, 30). 
% goles(cervecero, 28, 18).
% goles(almagro, 30, 4). 
goles(el_rejunte, 24, 9).
goles(katry, 15, 11).
goles(depo_funebreros, 22, 17).
goles(verdao, 9, 19).
goles(ruca_hue_juniors, 31, 36).
goles(los_pumas, 14, 12).
goles(depo_mep, 10, 11).
goles(instituto, 8, 23).
goles(los_elegidos, 27, 21).
goles(la_corona, 26, 32).
goles(la_coruna, 7, 21).
goles(ruca_hue, 13, 24).
goles(surland_fc, 15, 31).
goles(depo_tercer_tiempo, 16, 14).
goles(depo_fv, 17, 27).
goles(camellos, 12, 16).
goles(fc_dios, 7, 7).

% DIFERENCIA DE GOLES (+/-)
diferencia_goles(ing, 3).
diferencia_goles(depo_globales, 12). 
diferencia_goles(los_pioneros, 6).
diferencia_goles(cervecero, 11).
diferencia_goles(almagro, 26).
diferencia_goles(el_rejunte, 15).
diferencia_goles(katry, 4).
diferencia_goles(depo_funebreros, 5).
diferencia_goles(verdao, -10).
diferencia_goles(ruca_hue_juniors, -5).
diferencia_goles(los_pumas, 2).
diferencia_goles(depo_mep, -1).
diferencia_goles(instituto, -15).
diferencia_goles(los_elegidos, 6).
diferencia_goles(la_corona, -6).
diferencia_goles(la_coruna, -14).
diferencia_goles(ruca_hue, -11).
diferencia_goles(surland_fc, -16).
diferencia_goles(depo_tercer_tiempo, 2).
diferencia_goles(depo_fv, -10).
diferencia_goles(camellos, -4).
diferencia_goles(fc_dios, 0).

% ESTADÍSTICAS (equipo, PJ, PG, PE, PP)
estadisticas(ing, 9, 5, 1, 3).
estadisticas(depo_globales, 11, 8, 1, 2).
estadisticas(los_pioneros, 14, 8, 0, 6).
estadisticas(cervecero, 12, 8, 2, 2). 
estadisticas(almagro, 8, 8, 0, 0). 
estadisticas(el_rejunte, 6, 5, 0, 1).
estadisticas(katry, 7, 5, 0, 2).
estadisticas(depo_funebreros, 8, 4, 0, 4).
estadisticas(verdao, 7, 2, 0, 5).
estadisticas(ruca_hue_juniors, 14, 5, 2, 7).
estadisticas(los_pumas, 7, 3, 1, 3).
estadisticas(depo_mep, 5, 3, 0, 2).
estadisticas(instituto, 10, 1, 0, 9).
estadisticas(los_elegidos, 10, 6, 1, 3).
estadisticas(la_corona, 11, 3, 1, 7).
estadisticas(la_coruna, 7, 1, 0, 6).
estadisticas(ruca_hue, 8, 0, 3, 5).
estadisticas(surland_fc, 9, 2, 0, 7).
estadisticas(depo_tercer_tiempo, 7, 2, 2, 3).
estadisticas(depo_fv, 7, 2, 0, 5).
estadisticas(camellos, 6, 3, 0, 3).
estadisticas(fc_dios, 5, 3, 0, 2).


% FECHA 1
partido(2, depo_globales, depo_tercer_tiempo).
partido(3, los_pioneros, surland_fc).
partido(4, cervecero, ruca_hue).
partido(5, almagro, la_coruna).
partido(6, el_rejunte, la_corona).
partido(9, verdao, depo_mep).

% FECHA 2
partido(11, depo_tercer_tiempo, ing).
partido(17, instituto, el_rejunte).
partido(18, depo_mep, katry).
partido(19, los_pumas, depo_funebreros).

% FECHA 3
partido(21, ing, surland_fc).
partido(23, depo_fv, la_coruna).
partido(26, cervecero, instituto).
partido(28, el_rejunte, los_pumas).
partido(29, katry, ruca_hue_juniors).

% FECHA 4
partido(32, la_coruna, surland_fc).
partido(34, los_elegidos, depo_fv).
partido(35, instituto, depo_globales).
partido(38, ruca_hue_juniors, almagro).
partido(39, verdao, el_rejunte).

% FECHA 5
partido(41, ing, la_coruna).
partido(45, depo_fv, depo_mep).
partido(48, cervecero, verdao).
partido(49, almagro, depo_funebreros).

% FECHA 6
partido(51, la_corona, ing).
partido(52, los_elegidos, la_coruna).
partido(53, instituto, ruca_hue).
partido(54, depo_mep, surland_fc).
partido(56, ruca_hue_juniors, depo_fv).
partido(59, katry, cervecero).

% FECHA 7
partido(61, ing, los_elegidos).
partido(62, la_corona, instituto).
partido(63, la_coruna, depo_mep).
partido(64, ruca_hue, los_pumas).
partido(66, depo_tercer_tiempo, verdao).
partido(67, depo_fv, depo_funebreros).
partido(68, depo_globales, katry).
partido(69, los_pioneros, el_rejunte).

% FECHA 8
partido(72, depo_mep, los_elegidos).
partido(73, los_pumas, la_corona).
partido(75, verdao, ruca_hue).
partido(76, depo_funebreros, surland_fc).
partido(77, katry, depo_tercer_tiempo).


% FECHA 9
partido(81, ing, depo_mep).
partido(84, la_corona, verdao).
partido(85, la_coruna, depo_funebreros).
partido(86, ruca_hue, katry).
partido(87, surland_fc, el_rejunte).
partido(88, depo_tercer_tiempo, almagro).
partido(89, depo_fv, cervecero).
partido(90, depo_globales, los_pioneros).

% FECHA 10
partido(91, los_pumas, ing).
partido(94, depo_funebreros, los_elegidos).
partido(95, katry, la_corona).
partido(96, el_rejunte, la_coruna).
partido(97, almagro, ruca_hue).
partido(98, cervecero, surland_fc).
partido(100, depo_globales, depo_fv).

% FECHA 11
partido(101, ing, ruca_hue_juniors).
partido(103, depo_mep, depo_funebreros).
partido(104, instituto, katry).
partido(105, los_elegidos, el_rejunte).
partido(106, la_corona, almagro).
partido(110, depo_tercer_tiempo, depo_fv).

% FECHA 12
partido(111, verdao, ing).
partido(112, depo_funebreros, ruca_hue_juniors).
partido(113, katry, los_pumas).
partido(114, el_rejunte, depo_mep).
partido(115, almagro, instituto).
partido(119, depo_fv, ruca_hue).
partido(120, depo_tercer_tiempo, surland_fc).

% FECHA 13
partido(122, verdao, katry).
partido(123, ruca_hue_juniors, el_rejunte).
partido(124, los_pumas, almagro).
partido(127, los_elegidos, depo_globales).
partido(129, la_coruna, depo_tercer_tiempo).

% FECHA 14
partido(133, almagro, verdao).
partido(135, los_pioneros, los_pumas).
partido(136, depo_globales, depo_mep).
partido(137, depo_fv, instituto).
partido(138, depo_tercer_tiempo, los_elegidos).

% FECHA 15
partido(144, verdao, los_pioneros).
partido(146, los_pumas, depo_fv).
partido(148, instituto, surland_fc).
partido(149, los_elegidos, ruca_hue).
partido(150, la_corona, la_coruna).

% FECHA 16
partido(157, surland_fc, los_pumas).
partido(158, ruca_hue, depo_mep).
partido(159, la_coruna, instituto).

% FECHA 17
partido(162, almagro, los_pioneros).
partido(163, el_rejunte, depo_globales).
partido(165, depo_funebreros, depo_tercer_tiempo).
partido(168, los_pumas, la_coruna).
partido(169, depo_mep, la_corona).

% FECHA 18
partido(173, depo_fv, almagro).
partido(174, depo_tercer_tiempo, el_rejunte).
partido(175, surland_fc, katry).
partido(176, ruca_hue, depo_funebreros).
partido(177, la_coruna, verdao).
partido(180, instituto, depo_mep).

% FECHA 19
partido(181, ing, depo_globales).
partido(183, cervecero, depo_tercer_tiempo).
partido(185, el_rejunte, ruca_hue).
partido(186, katry, la_coruna).
partido(187, depo_funebreros, la_corona).
partido(188, verdao, los_elegidos).
partido(190, los_pumas, depo_mep).

% CRUCES ADICIONALES INFERIDOS - CAMELLOS Y FC DIOS
% Sin fecha asignada. Se excluyen todos los enfrentamientos con resultado conocido.
partido(191, ing, camellos).
partido(192, ing, fc_dios).
partido(193, depo_globales, fc_dios).
partido(194, los_pioneros, fc_dios).
partido(195, cervecero, camellos).
partido(196, cervecero, fc_dios).
partido(197, almagro, camellos).
partido(198, almagro, fc_dios).
partido(199, el_rejunte, camellos).
partido(200, el_rejunte, fc_dios).
partido(201, katry, camellos).
partido(202, katry, fc_dios).
partido(203, depo_funebreros, camellos).
partido(204, depo_funebreros, fc_dios).
partido(205, verdao, camellos).
partido(206, verdao, fc_dios).
partido(207, ruca_hue_juniors, camellos).
partido(208, los_pumas, camellos).
partido(209, los_pumas, fc_dios).
partido(210, depo_mep, camellos).
partido(211, depo_mep, fc_dios).
partido(212, los_elegidos, camellos).
partido(213, ruca_hue, camellos).
partido(214, ruca_hue, fc_dios).
partido(215, surland_fc, fc_dios).
partido(216, depo_tercer_tiempo, camellos).
partido(217, depo_tercer_tiempo, fc_dios).
partido(218, depo_fv, camellos).
partido(219, depo_fv, fc_dios).
partido(220, camellos, fc_dios).


% RESULTADOS CONFIRMADOS DISPONIBLES (local/visitante según captura, no necesariamente oficial)
% resultado(Equipo1, Equipo2, Goles1, Goles2).
% Solo los 69 resultados visibles o aportados; no es el historial completo.
% NO volver a sumar estos resultados a puntos/2 ni estadisticas/5.
resultado(depo_mep, depo_tercer_tiempo, 2, 1).
resultado(los_pioneros, depo_fv, 5, 3).
resultado(los_pioneros, depo_tercer_tiempo, 1, 0).
resultado(cervecero, depo_mep, 3, 1).
resultado(ing, instituto, 2, 1).
resultado(almagro, los_elegidos, 2, 0).
resultado(el_rejunte, depo_fv, 6, 0).
resultado(los_pioneros, ruca_hue, 4, 1).
resultado(ruca_hue_juniors, verdao, 4, 2).
resultado(los_pumas, ruca_hue_juniors, 2, 0).
resultado(depo_globales, la_coruna, 5, 1).
resultado(depo_fv, verdao, 1, 2).
resultado(instituto, depo_tercer_tiempo, 4, 3).
resultado(depo_globales, verdao, 3, 0).
resultado(depo_tercer_tiempo, la_corona, 4, 1).
resultado(almagro, ing, 5, 1).
resultado(ruca_hue_juniors, surland_fc, 8, 1).
resultado(depo_tercer_tiempo, los_pumas, 3, 1).
resultado(la_corona, ruca_hue_juniors, 3, 1).
resultado(los_elegidos, instituto, 3, 1).
resultado(surland_fc, verdao, 5, 1).
resultado(cervecero, ruca_hue_juniors, 3, 2).
resultado(depo_funebreros, los_pioneros, 5, 0).
resultado(almagro, surland_fc, 6, 0).
resultado(katry, los_pioneros, 3, 1).
resultado(la_corona, depo_fv, 4, 5).
resultado(depo_globales, surland_fc, 2, 0).
resultado(los_elegidos, surland_fc, 2, 1).
resultado(depo_mep, ruca_hue_juniors, 3, 1).
resultado(depo_tercer_tiempo, ruca_hue, 2, 2).
resultado(depo_fv, surland_fc, 4, 1).
resultado(depo_globales, camellos, 3, 1).
resultado(ruca_hue_juniors, instituto, 2, 0).
resultado(el_rejunte, cervecero, 3, 0).
resultado(ruca_hue_juniors, la_coruna, 2, 0).
resultado(el_rejunte, ing, 5, 1).
resultado(almagro, depo_mep, 5, 1).
resultado(ruca_hue_juniors, fc_dios, 2, 1).
resultado(los_elegidos, los_pumas, 3, 3).
resultado(los_pioneros, camellos, 7, 2).
resultado(camellos, instituto, 2, 0).
resultado(los_pumas, verdao, 2, 0).
resultado(camellos, la_coruna, 2, 0).
resultado(los_pioneros, instituto, 2, 0).
resultado(ruca_hue_juniors, depo_tercer_tiempo, 3, 3).
resultado(fc_dios, la_coruna, 2, 0).
resultado(fc_dios, instituto, 2, 0).
resultado(los_pumas, instituto, 2, 0).
resultado(los_elegidos, katry, 0, 5).
resultado(almagro, depo_globales, 3, 0).
resultado(los_elegidos, los_pioneros, 5, 1).
resultado(camellos, surland_fc, 3, 2).
resultado(depo_globales, los_pumas, 3, 2).
resultado(los_pioneros, la_coruna, 2, 0).
resultado(surland_fc, ruca_hue, 3, 2).
resultado(cervecero, depo_funebreros, 5, 2).
resultado(depo_funebreros, instituto, 2, 0).
resultado(cervecero, los_pumas, 3, 2).
resultado(fc_dios, la_corona, 2, 1).
resultado(los_elegidos, ruca_hue_juniors, 6, 4).
resultado(la_corona, surland_fc, 3, 2).
resultado(depo_mep, los_pioneros, 3, 1).
resultado(los_elegidos, fc_dios, 4, 0).
resultado(los_pioneros, la_corona, 3, 1).
resultado(la_corona, ruca_hue, 3, 3).
resultado(depo_globales, la_corona, 3, 2).
resultado(los_elegidos, la_corona, 4, 2).
resultado(la_corona, camellos, 4, 2).
resultado(cervecero, la_corona, 3, 2).

