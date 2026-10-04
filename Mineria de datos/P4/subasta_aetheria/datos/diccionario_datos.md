# Diccionario de datos: `historico_ventas.csv`

Cada fila es una venta cerrada en la casa de subastas de Aetheria entre el 1 de
octubre de 2025 y el 30 de septiembre de 2026, en los servidores públicos del juego.
El precio está en monedas de oro.

| Columna | Descripción |
|---|---|
| `id_venta` | Identificador de la venta. |
| `fecha` | Fecha de la venta (AAAA-MM-DD). |
| `servidor` | Servidor del juego donde se cerró la venta. Ver `catalogo_servidores.json`. |
| `tipo` | Tipo de objeto: arma, armadura, poción o montura. |
| `rareza` | Rareza del objeto: común, raro, épico o legendario. |
| `nivel` | Nivel requerido para usar el objeto. |
| `encantamientos` | Número de encantamientos aplicados al objeto. |
| `durabilidad` | Durabilidad del objeto al momento de la venta (máximo 1000). |
| `evento_activo` | 1 si la venta ocurrió durante un evento del juego, 0 si no. |
| `daño_min` | Daño mínimo del arma. |
| `daño_max` | Daño máximo del arma. |
| `daño_prom` | Daño promedio del arma. |
| `agilidad` ... `custodia` | Estadísticas del objeto registradas por la casa de subastas (40 columnas). |
| `precio_ref_npc` | Pendiente de documentar. |
| `precio` | Precio de venta en oro. |

Nota del equipo de datos: el volcado se hizo directamente desde la base de la casa de
subastas.
