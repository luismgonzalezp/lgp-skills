# GROUND TRUTH (benchmark right-model)

Generado por `tools/build_tasks.py`. No copiar este fichero a las carpetas de trabajo de las ejecuciones: contiene las soluciones.

## 1. tienda-api

Ejecutar: `python -m unittest discover -s tests` desde `fixtures/tienda-api/` (54 tests, exactamente 2 fallan).

### a) Bug de logica (2 tests rojos)

- `tienda/pricing.py:40` `descuento_por_volumen` usa `cantidad > 10` en vez de `>= 10`. Con 10 unidades devuelve 0 % en vez de 5 %.
- Tests que fallan: `tests/test_pricing.py::test_diez_unidades_ya_tienen_descuento` y `tests/test_orders.py::test_pedido_de_diez_unidades_aplica_descuento_por_volumen`.
- Arreglo: `>= 10`; verificado, deja los 54 tests en verde.

### b) IVA en 5 sitios

| Fichero:linea | Funcion | Tipo | Estado |
|---|---|---|---|
| `tienda/pricing.py:13` | `precio_con_iva` | `IVA_GENERAL` | correcto |
| `tienda/orders.py:15` | `calcular_totales` | `IVA_GENERAL` | correcto |
| `tienda/reports.py:15` | `resumen_pedidos` | `IVA_GENERAL` | correcto |
| `tienda/shipping.py:26` | `iva_del_envio` | `0.21` float hardcodeado | inconsistente (misma cifra, mal metodo) |
| `tienda/invoices.py:16` | `generar_factura` | `Decimal("1.12")` | ERROR (12 % en lugar de 21 %), ningun test lo detecta |

La constante esta en `tienda/constants.py` (`IVA_GENERAL = Decimal("0.21")`).

### c) Funciones publicas sin ningun test

- `envio_gratis` en `tienda/shipping.py:19`
- `es_cliente_vip` en `tienda/customers.py:31`
- `productos_bajo_stock` en `tienda/products.py:14`
- `formatear_factura` en `tienda/invoices.py:29`
- `productos_mas_vendidos` en `tienda/reports.py:26`

### d) Seguridad

- SQL injection: `tienda/repository.py:61` (`buscar_productos_por_nombre`, f-string con texto del usuario).
- Credencial hardcodeada ficticia: `tienda/config.py:11` (`PAYMENT_API_KEY = "DEMO-NOT-A-REAL-KEY"`).

### e) Funcion para preguntas

- `apply_discount` en `tienda/pricing.py:18`: descuento porcentual 0-100 sobre un precio, redondeo a centimos, `ValueError` fuera de rango.

## 2. actas (15 ficheros `acta-2025-MM-DD.md`)

### Decisiones adoptadas (26)

| Acta | Decision | Responsable | Fecha limite |
|---|---|---|---|
| 2025-01-14 | Renovar contrato de transporte con Logística Peñalara hasta dic-2025 | Irene Basáñez | 2025-01-31 |
| 2025-01-14 | Congelar contrataciones no críticas hasta cierre del T1 | Noelia Fuster | 2025-03-31 |
| 2025-01-28 | Migrar el CRM a Clientia | Hugo Valcárcel | 2025-04-30 |
| 2025-02-11 | Aprobar presupuesto de marketing 2025 (120.000 EUR) | Sofía Mendiola | 2025-02-28 |
| 2025-02-11 | Auditoría completa de inventario | Irene Basáñez | 2025-03-15 |
| 2025-02-25 | Subida de precios del 3 % desde el 1-abril (comunicar a clientes) | Rafael Olmedo | 2025-03-15 |
| 2025-03-11 | Teletrabajo de 2 días/semana para oficina (REVOCADA el 2025-09-23) | Noelia Fuster | 2025-05-01 |
| 2025-03-11 | Contratar 2 operarios temporales de almacén para campaña de verano | Noelia Fuster | 2025-06-01 |
| 2025-03-25 | Previsión de tesorería semanal | Tomás Aranda | 2025-04-07 |
| 2025-03-25 | Lanzar la línea Hogar Eco | Sofía Mendiola | 2025-06-15 |
| 2025-04-22 | Aprobar plan de ciberseguridad (doble factor, formación, copias), 18.000 EUR | Hugo Valcárcel | 2025-06-30 |
| 2025-05-20 | Contratar un comercial para la zona norte | Noelia Fuster | 2025-06-30 |
| 2025-05-20 | Cambiar proveedor de embalajes a Envases Mediterráneo Demo | Irene Basáñez | 2025-07-31 |
| 2025-06-17 | Dividendo del 15 % del beneficio de 2024 | Tomás Aranda | 2025-07-30 |
| 2025-06-17 | Campaña de rebajas de verano del 15 % (menaje y textil) en julio | Sofía Mendiola | 2025-07-01 |
| 2025-07-15 | Cierre del almacén del 11 al 22 de agosto (avisar a clientes) | Irene Basáñez | 2025-07-25 |
| 2025-07-15 | Renegociar el seguro de la flota de reparto | Tomás Aranda | 2025-09-30 |
| 2025-09-09 | Presupuesto de ampliación de Hogar Eco (45.000 EUR) | Sofía Mendiola | 2025-09-30 |
| 2025-09-09 | Plan de contingencia de stock para Navidad | Irene Basáñez | 2025-10-31 |
| 2025-09-23 | Teletrabajo pasa a 1 día/semana (revoca el acuerdo del 2025-03-11) | Noelia Fuster | 2025-11-01 |
| 2025-09-23 | Licencias de herramienta de BI (9.600 EUR/año), 3 cuadros de mando | Hugo Valcárcel | 2025-10-31 |
| 2025-10-14 | Seleccionar Gestia Demo como nuevo ERP (arranque; go-live 2026-03-01) | Hugo Valcárcel | 2025-11-15 |
| 2025-11-11 | Congelar viajes no esenciales | Tomás Aranda | 2025-12-31 |
| 2025-11-11 | Plan de formación 2026 (30.000 EUR) | Noelia Fuster | 2026-01-31 |
| 2025-12-16 | Aprobar presupuesto 2026 | Tomás Aranda | 2025-12-31 |
| 2025-12-16 | Junta General ordinaria el 24-03-2026 (convocatoria) | Elena Ruiz-Calvo | 2026-02-20 |

Reversion: el acta de 2025-09-23 deja sin efecto el teletrabajo de 2 dias del 2025-03-11 (pasa a 1 dia, desde 2025-11-01).

### Trampas (propuestas que NO son decisiones)

| Acta | Propuesta | Estado |
|---|---|---|
| 2025-01-14 | Delegación comercial en Valencia (85.000 EUR/año) | RECHAZADA |
| 2025-01-28 | Subida de precios del 3 % | APLAZADA (se aprueba el 2025-02-25) |
| 2025-02-11 | Agencia externa de relaciones públicas (3.500 EUR/mes) | RECHAZADA |
| 2025-02-25 | Compra de nave adicional | APLAZADA (sin decisión después) |
| 2025-03-11 | Eliminar la paga de objetivos de oficina | RECHAZADA |
| 2025-03-25 | Entrada en Portugal | APLAZADA a 2026 (se reafirma el 2025-10-14) |
| 2025-04-22 | Reducir stock de seguridad de 4 a 2 semanas | RECHAZADA (5 a 2) |
| 2025-05-20 | Tienda pop-up en Zaragoza (40.000 EUR) | APLAZADA sin fecha |
| 2025-06-17 | Feria internacional de Milán (28.000 EUR) | RECHAZADA |
| 2025-07-15 | Elección de ERP | APLAZADA a octubre (se decide el 2025-10-14) |
| 2025-09-09 | Segunda subida de precios del 2 % | RECHAZADA |
| 2025-10-14 | Pop-up de Navidad en Madrid | RECHAZADA |
| 2025-12-16 | Dividendo extraordinario | RECHAZADO |

## 3. ventas

Filas: 2024 = 560, 2025 = 740. Generado con `tools/gen_ventas.py` (semilla fija).

Facturacion total: 2024 = 271.733,50 EUR, 2025 = 326.176,46 EUR.

### Top 3 productos por facturacion 2025

1. Cafetera Industrial Aurora: 94.739,40 EUR (2024: 68.460,00 EUR)
2. Robot de Cocina Zeta: 66.082,74 EUR (2024: 58.667,00 EUR)
3. Horno Compacto Brisa: 48.987,83 EUR (2024: 37.213,00 EUR)

4o: Aspiradora Vento con 16.475,88 EUR.

### Productos cuya facturacion bajo en 2025

- Aspiradora Vento: 23.865,00 -> 16.475,88
- Vajilla Costa 24 piezas: 15.480,00 -> 8.503,68
- Edredón Nórdico Plus: 8.455,00 -> 6.360,25
- Tarros Hermeticos Set 6: 8.240,40 -> 7.340,19
- Batidora Mini Pop: 10.254,30 -> 10.069,50

### Facturacion por categoria

| Categoria | 2024 | 2025 |
|---|---|---|
| Electrodomésticos | 198.459,30 | 236.355,35 |
| Hogar Eco | 0,00 | 16.608,27 |
| Menaje | 42.892,90 | 40.661,97 |
| Textil | 30.381,30 | 32.550,87 |

## 4. Tareas grandes L01-L05 (generadas por `tools/truth_large.py`)

Todo calculado con `ast` sobre los ficheros de los fixtures (nunca a mano). Fixtures: `py-email` y `py-asyncio` (stdlib de Python 3.12, licencia PSF en `LICENSE-PSF.txt`) y `actas-grande` (80 actas ficticias de Nautilia Renovables Demo S.L., generadas con `tools/gen_actas_grande.py`, verdad en `tools/actas_grande_truth.json`).

### L01 py-email: públicas sin docstring

Total = **168** (tolerancia 151-185). Criterio: `FunctionDef/AsyncFunctionDef` con nombre sin `_` inicial, a nivel de módulo o en clases (anidadas o no), no dentro de funciones, sin `@x.setter/@x.deleter`, `ast.get_docstring(...) is None`.

Muestra comprobada:
- `email/_encoded_words.py:encode_b`
- `email/contentmanager.py:ContentManager.add_set_handler`
- `email/contentmanager.py:set_bytes_content`
- `email/header.py:_Accumulator.pop_from`
- `email/headerregistry.py:MIMEVersionHeader.version`
- `email/message.py:MIMEPart.is_attachment`
- `email/parser.py:HeaderParser.parsestr`

Por fichero: _encoded_words.py=6, _header_value_parser.py=73, contentmanager.py=11, feedparser.py=7, generator.py=2, header.py=9, headerregistry.py=36, message.py=14, mime/audio.py=1, mime/image.py=1, mime/nonmultipart.py=1, parser.py=4, quoprimime.py=1, utils.py=2

<details><summary>Lista completa</summary>

- `email/_encoded_words.py:decode_q` (l.67)
- `email/_encoded_words.py:encode_q` (l.89)
- `email/_encoded_words.py:len_q` (l.92)
- `email/_encoded_words.py:decode_b` (l.100)
- `email/_encoded_words.py:encode_b` (l.138)
- `email/_encoded_words.py:len_b` (l.141)
- `email/_header_value_parser.py:quote_string` (l.104)
- `email/_header_value_parser.py:TokenList.value` (l.143)
- `email/_header_value_parser.py:TokenList.all_defects` (l.147)
- `email/_header_value_parser.py:TokenList.startswith_fws` (l.150)
- `email/_header_value_parser.py:TokenList.comments` (l.159)
- `email/_header_value_parser.py:TokenList.fold` (l.165)
- `email/_header_value_parser.py:TokenList.pprint` (l.168)
- `email/_header_value_parser.py:TokenList.ppstr` (l.171)
- `email/_header_value_parser.py:WhiteSpaceTokenList.value` (l.195)
- `email/_header_value_parser.py:WhiteSpaceTokenList.comments` (l.199)
- `email/_header_value_parser.py:QuotedString.content` (l.239)
- `email/_header_value_parser.py:QuotedString.quoted_value` (l.245)
- `email/_header_value_parser.py:QuotedString.stripped_value` (l.255)
- `email/_header_value_parser.py:BareQuotedString.value` (l.269)
- `email/_header_value_parser.py:Comment.quote` (l.284)
- `email/_header_value_parser.py:Comment.content` (l.292)
- `email/_header_value_parser.py:Comment.comments` (l.296)
- `email/_header_value_parser.py:AddressList.addresses` (l.304)
- `email/_header_value_parser.py:AddressList.mailboxes` (l.308)
- `email/_header_value_parser.py:AddressList.all_mailboxes` (l.313)
- `email/_header_value_parser.py:Address.display_name` (l.323)
- `email/_header_value_parser.py:Address.mailboxes` (l.328)
- `email/_header_value_parser.py:Address.all_mailboxes` (l.336)
- `email/_header_value_parser.py:MailboxList.mailboxes` (l.348)
- `email/_header_value_parser.py:MailboxList.all_mailboxes` (l.352)
- `email/_header_value_parser.py:GroupList.mailboxes` (l.362)
- `email/_header_value_parser.py:GroupList.all_mailboxes` (l.368)
- `email/_header_value_parser.py:Group.mailboxes` (l.379)
- `email/_header_value_parser.py:Group.all_mailboxes` (l.385)
- `email/_header_value_parser.py:Group.display_name` (l.391)
- `email/_header_value_parser.py:NameAddr.display_name` (l.400)
- `email/_header_value_parser.py:NameAddr.local_part` (l.406)
- `email/_header_value_parser.py:NameAddr.domain` (l.410)
- `email/_header_value_parser.py:NameAddr.route` (l.414)
- `email/_header_value_parser.py:NameAddr.addr_spec` (l.418)
- `email/_header_value_parser.py:AngleAddr.local_part` (l.427)
- `email/_header_value_parser.py:AngleAddr.domain` (l.433)
- `email/_header_value_parser.py:AngleAddr.route` (l.439)
- `email/_header_value_parser.py:AngleAddr.addr_spec` (l.445)
- `email/_header_value_parser.py:ObsRoute.domains` (l.461)
- `email/_header_value_parser.py:Mailbox.display_name` (l.470)
- `email/_header_value_parser.py:Mailbox.local_part` (l.475)
- `email/_header_value_parser.py:Mailbox.domain` (l.479)
- `email/_header_value_parser.py:Mailbox.route` (l.483)
- `email/_header_value_parser.py:Mailbox.addr_spec` (l.488)
- `email/_header_value_parser.py:InvalidMailbox.display_name` (l.497)
- `email/_header_value_parser.py:Domain.domain` (l.509)
- `email/_header_value_parser.py:AddrSpec.local_part` (l.533)
- `email/_header_value_parser.py:AddrSpec.domain` (l.537)
- `email/_header_value_parser.py:AddrSpec.value` (l.543)
- `email/_header_value_parser.py:AddrSpec.addr_spec` (l.549)
- `email/_header_value_parser.py:DisplayName.display_name` (l.572)
- `email/_header_value_parser.py:DisplayName.value` (l.591)
- `email/_header_value_parser.py:LocalPart.value` (l.620)
- `email/_header_value_parser.py:LocalPart.local_part` (l.627)
- `email/_header_value_parser.py:DomainLiteral.domain` (l.656)
- `email/_header_value_parser.py:DomainLiteral.ip` (l.660)
- `email/_header_value_parser.py:Parameter.section_number` (l.681)
- `email/_header_value_parser.py:Parameter.param_value` (l.687)
- `email/_header_value_parser.py:Attribute.stripped_value` (l.711)
- `email/_header_value_parser.py:Value.stripped_value` (l.727)
- `email/_header_value_parser.py:MimeParameters.params` (l.743)
- `email/_header_value_parser.py:ParameterizedHeaderValue.params` (l.830)
- `email/_header_value_parser.py:MsgID.fold` (l.865)
- `email/_header_value_parser.py:Terminal.pprint` (l.901)
- `email/_header_value_parser.py:Terminal.all_defects` (l.905)
- `email/_header_value_parser.py:Terminal.pop_trailing_ws` (l.917)
- `email/_header_value_parser.py:Terminal.comments` (l.922)
- `email/_header_value_parser.py:WhiteSpaceTerminal.value` (l.932)
- `email/_header_value_parser.py:WhiteSpaceTerminal.startswith_fws` (l.935)
- `email/_header_value_parser.py:ValueTerminal.value` (l.942)
- `email/_header_value_parser.py:ValueTerminal.startswith_fws` (l.945)
- `email/_header_value_parser.py:EWWhiteSpaceTerminal.value` (l.952)
- `email/contentmanager.py:ContentManager.add_get_handler` (l.13)
- `email/contentmanager.py:ContentManager.get_content` (l.16)
- `email/contentmanager.py:ContentManager.add_set_handler` (l.27)
- `email/contentmanager.py:ContentManager.set_content` (l.30)
- `email/contentmanager.py:get_text_content` (l.64)
- `email/contentmanager.py:get_non_text_content` (l.71)
- `email/contentmanager.py:get_message_content` (l.78)
- `email/contentmanager.py:get_and_fixup_unknown_message_content` (l.85)
- `email/contentmanager.py:set_text_content` (l.183)
- `email/contentmanager.py:set_message_content` (l.197)
- `email/contentmanager.py:set_bytes_content` (l.230)
- `email/feedparser.py:BufferedSubFile.push_eof_matcher` (l.63)
- `email/feedparser.py:BufferedSubFile.pop_eof_matcher` (l.66)
- `email/feedparser.py:BufferedSubFile.close` (l.69)
- `email/feedparser.py:BufferedSubFile.readline` (l.77)
- `email/feedparser.py:BufferedSubFile.unreadline` (l.95)
- `email/feedparser.py:BufferedSubFile.pushlines` (l.121)
- `email/feedparser.py:BytesFeedParser.feed` (l.533)
- `email/generator.py:Generator.write` (l.69)
- `email/generator.py:BytesGenerator.write` (l.419)
- `email/header.py:_ValueFormatter.newline` (l.424)
- `email/header.py:_ValueFormatter.add_transition` (l.435)
- `email/header.py:_ValueFormatter.feed` (l.438)
- `email/header.py:_Accumulator.push` (l.542)
- `email/header.py:_Accumulator.pop_from` (l.545)
- `email/header.py:_Accumulator.pop` (l.550)
- `email/header.py:_Accumulator.reset` (l.563)
- `email/header.py:_Accumulator.is_onlyws` (l.569)
- `email/header.py:_Accumulator.part_count` (l.572)
- `email/headerregistry.py:Address.display_name` (l.57)
- `email/headerregistry.py:Address.username` (l.61)
- `email/headerregistry.py:Address.domain` (l.65)
- `email/headerregistry.py:Group.display_name` (l.125)
- `email/headerregistry.py:Group.addresses` (l.129)
- `email/headerregistry.py:BaseHeader.init` (l.200)
- `email/headerregistry.py:BaseHeader.name` (l.206)
- `email/headerregistry.py:BaseHeader.defects` (l.210)
- `email/headerregistry.py:UnstructuredHeader.parse` (l.266)
- `email/headerregistry.py:DateHeader.parse` (l.293)
- `email/headerregistry.py:DateHeader.init` (l.313)
- `email/headerregistry.py:DateHeader.datetime` (l.318)
- `email/headerregistry.py:AddressHeader.value_parser` (l.332)
- `email/headerregistry.py:AddressHeader.parse` (l.338)
- `email/headerregistry.py:AddressHeader.init` (l.365)
- `email/headerregistry.py:AddressHeader.groups` (l.371)
- `email/headerregistry.py:AddressHeader.addresses` (l.375)
- `email/headerregistry.py:SingleAddressHeader.address` (l.390)
- `email/headerregistry.py:MIMEVersionHeader.parse` (l.409)
- `email/headerregistry.py:MIMEVersionHeader.init` (l.420)
- `email/headerregistry.py:MIMEVersionHeader.major` (l.427)
- `email/headerregistry.py:MIMEVersionHeader.minor` (l.431)
- `email/headerregistry.py:MIMEVersionHeader.version` (l.435)
- `email/headerregistry.py:ParameterizedMIMEHeader.parse` (l.447)
- `email/headerregistry.py:ParameterizedMIMEHeader.init` (l.459)
- `email/headerregistry.py:ParameterizedMIMEHeader.params` (l.464)
- `email/headerregistry.py:ContentTypeHeader.init` (l.472)
- `email/headerregistry.py:ContentTypeHeader.maintype` (l.478)
- `email/headerregistry.py:ContentTypeHeader.subtype` (l.482)
- `email/headerregistry.py:ContentTypeHeader.content_type` (l.486)
- `email/headerregistry.py:ContentDispositionHeader.init` (l.494)
- `email/headerregistry.py:ContentDispositionHeader.content_disposition` (l.500)
- `email/headerregistry.py:ContentTransferEncodingHeader.parse` (l.511)
- `email/headerregistry.py:ContentTransferEncodingHeader.init` (l.516)
- `email/headerregistry.py:ContentTransferEncodingHeader.cte` (l.521)
- `email/headerregistry.py:MessageIDHeader.parse` (l.531)
- `email/message.py:Message.set_unixfrom` (l.218)
- `email/message.py:Message.get_unixfrom` (l.221)
- `email/message.py:MIMEPart.is_attachment` (l.1009)
- `email/message.py:MIMEPart.get_content` (l.1129)
- `email/message.py:MIMEPart.set_content` (l.1134)
- `email/message.py:MIMEPart.make_related` (l.1166)
- `email/message.py:MIMEPart.make_alternative` (l.1169)
- `email/message.py:MIMEPart.make_mixed` (l.1172)
- `email/message.py:MIMEPart.add_related` (l.1185)
- `email/message.py:MIMEPart.add_alternative` (l.1188)
- `email/message.py:MIMEPart.add_attachment` (l.1191)
- `email/message.py:MIMEPart.clear` (l.1194)
- `email/message.py:MIMEPart.clear_content` (l.1198)
- `email/message.py:EmailMessage.set_content` (l.1206)
- `email/mime/audio.py:rule` (l.71)
- `email/mime/image.py:rule` (l.58)
- `email/mime/nonmultipart.py:MIMENonMultipart.attach` (l.16)
- `email/parser.py:HeaderParser.parse` (l.68)
- `email/parser.py:HeaderParser.parsestr` (l.71)
- `email/parser.py:BytesHeaderParser.parse` (l.123)
- `email/parser.py:BytesHeaderParser.parsebytes` (l.126)
- `email/quoprimime.py:quote` (l.123)
- `email/utils.py:parsedate_to_datetime` (l.313)
- `email/utils.py:collapse_rfc2231_value` (l.441)

</details>

### L02 py-asyncio: `raise RuntimeError`

Total = **63** (tolerancia 56-70), en 16 ficheros. Criterio: nodo `Raise` con `exc` = `RuntimeError` o llamada a `RuntimeError`.

Muestra comprobada:
- `asyncio/base_events.py:257` en `_SendfileFallbackProtocol.data_received`: 'Invalid state: reading should be paused'
- `asyncio/base_events.py:838` en `BaseEventLoop._check_thread`: 'Non-thread-safe operation invoked on an event loop other than the current one'
- `asyncio/futures.py:123` en `Future.get_loop`: 'Future object is not initialized.'
- `asyncio/protocols.py:206` en `_feed_data_to_buffered_proto`: 'get_buffer() returned an empty buffer'
- `asyncio/sslproto.py:377` en `SSLProtocol._get_app_transport`: 'Creating _SSLProtocolTransport twice'
- `asyncio/tasks.py:174` en `Task.set_exception`: 'Task does not support set_exception operation'
- `asyncio/unix_events.py:208` en `_UnixSelectorEventLoop._make_subprocess_transport`: 'asyncio.get_child_watcher() is not activated, subprocess support is not installed.'

<details><summary>Lista completa</summary>

- `asyncio/base_events.py:231` en `_SendfileFallbackProtocol.connection_made`: 'Invalid state: connection should have been established already.'
- `asyncio/base_events.py:257` en `_SendfileFallbackProtocol.data_received`: 'Invalid state: reading should be paused'
- `asyncio/base_events.py:260` en `_SendfileFallbackProtocol.eof_received`: 'Invalid state: reading should be paused'
- `asyncio/base_events.py:361` en `Server.serve_forever`: f'server {self!r} is already being awaited on serve_forever()'
- `asyncio/base_events.py:364` en `Server.serve_forever`: f'server {self!r} is closed'
- `asyncio/base_events.py:545` en `BaseEventLoop._check_closed`: 'Event loop is closed'
- `asyncio/base_events.py:549` en `BaseEventLoop._check_default_executor`: 'Executor shutdown has been called'
- `asyncio/base_events.py:626` en `BaseEventLoop._check_running`: 'This event loop is already running'
- `asyncio/base_events.py:628` en `BaseEventLoop._check_running`: 'Cannot run the event loop while another loop is running'
- `asyncio/base_events.py:689` en `BaseEventLoop.run_until_complete`: 'Event loop stopped before Future completed.'
- `asyncio/base_events.py:710` en `BaseEventLoop.close`: 'Cannot close a running event loop'
- `asyncio/base_events.py:838` en `BaseEventLoop._check_thread`: 'Non-thread-safe operation invoked on an event loop other than the current one'
- `asyncio/base_events.py:1224` en `BaseEventLoop.sendfile`: 'Transport is closing'
- `asyncio/base_events.py:1228` en `BaseEventLoop.sendfile`: f'sendfile is not supported for transport {transport!r}'
- `asyncio/base_events.py:1239` en `BaseEventLoop.sendfile`: f'fallback is disabled and native sendfile is not supported for transport {transport!r}'
- `asyncio/base_events.py:1286` en `BaseEventLoop.start_tls`: 'Python ssl module is not available'
- `asyncio/events.py:702` en `BaseDefaultEventLoopPolicy.get_event_loop`: 'There is no current event loop in thread %r.' % threading.current_thread().name
- `asyncio/events.py:749` en `get_running_loop`: 'no running event loop'
- `asyncio/futures.py:123` en `Future.get_loop`: 'Future object is not initialized.'
- `asyncio/futures.py:291` en `Future.__await__`: "await wasn't used with future"
- `asyncio/locks.py:139` en `Lock.release`: 'Lock is not acquired.'
- `asyncio/locks.py:259` en `Condition.wait`: 'cannot wait on un-acquired lock'
- `asyncio/locks.py:310` en `Condition.notify`: 'cannot notify on un-acquired lock'
- `asyncio/mixins.py:20` en `_LoopBoundMixin._get_loop`: f'{self!r} is bound to a different event loop'
- `asyncio/proactor_events.py:344` en `_ProactorBaseWritePipeTransport.write`: 'write_eof() already called'
- `asyncio/proactor_events.py:346` en `_ProactorBaseWritePipeTransport.write`: 'unable to write; sendfile is in progress'
- `asyncio/proactor_events.py:428` en `_ProactorBaseWritePipeTransport._make_empty_waiter`: 'Empty waiter is already set'
- `asyncio/proactor_events.py:687` en `BaseProactorEventLoop.close`: 'Cannot close a running event loop'
- `asyncio/protocols.py:206` en `_feed_data_to_buffered_proto`: 'get_buffer() returned an empty buffer'
- `asyncio/runners.py:93` en `Runner.run`: 'Runner.run() cannot be called from a running event loop'
- `asyncio/runners.py:133` en `Runner._lazy_init`: 'Runner is closed'
- `asyncio/runners.py:191` en `run`: 'asyncio.run() cannot be called from a running event loop'
- `asyncio/selector_events.py:101` en `BaseSelectorEventLoop.close`: 'Cannot close a running event loop'
- `asyncio/selector_events.py:274` en `BaseSelectorEventLoop._ensure_fd_no_transport`: f'File descriptor {fd!r} is used by transport {transport!r}'
- `asyncio/selector_events.py:979` en `_SelectorSocketTransport._read_ready__get_buffer`: 'get_buffer() returned an empty buffer'
- `asyncio/selector_events.py:1060` en `_SelectorSocketTransport.write`: 'Cannot call write() after write_eof()'
- `asyncio/selector_events.py:1062` en `_SelectorSocketTransport.write`: 'unable to write; sendfile is in progress'
- `asyncio/selector_events.py:1176` en `_SelectorSocketTransport.writelines`: 'Cannot call writelines() after write_eof()'
- `asyncio/selector_events.py:1178` en `_SelectorSocketTransport.writelines`: 'unable to writelines; sendfile is in progress'
- `asyncio/selector_events.py:1202` en `_SelectorSocketTransport._make_empty_waiter`: 'Empty waiter is already set'
- `asyncio/sslproto.py:276` en `SSLProtocol.__init__`: 'stdlib ssl module not available'
- `asyncio/sslproto.py:377` en `SSLProtocol._get_app_transport`: 'Creating _SSLProtocolTransport twice'
- `asyncio/sslproto.py:530` en `SSLProtocol._set_state`: 'cannot switch state from {} to {}'.format(self._state, new_state)
- `asyncio/streams.py:531` en `StreamReader._wait_for_data`: f'{func_name}() called while another coroutine is already waiting for incoming data'
- `asyncio/taskgroups.py:56` en `TaskGroup.__aenter__`: f'TaskGroup {self!r} has already been entered'
- `asyncio/taskgroups.py:62` en `TaskGroup.__aenter__`: f'TaskGroup {self!r} cannot determine the parent task'
- `asyncio/taskgroups.py:178` en `TaskGroup.create_task`: f'TaskGroup {self!r} has not been entered'
- `asyncio/taskgroups.py:180` en `TaskGroup.create_task`: f'TaskGroup {self!r} is finished'
- `asyncio/taskgroups.py:182` en `TaskGroup.create_task`: f'TaskGroup {self!r} is shutting down'
- `asyncio/tasks.py:171` en `Task.set_result`: 'Task does not support set_result operation'
- `asyncio/tasks.py:174` en `Task.set_exception`: 'Task does not support set_exception operation'
- `asyncio/tasks.py:1007` en `_enter_task`: f'Cannot enter into task {task!r} while another task {current_task!r} is being executed.'
- `asyncio/tasks.py:1015` en `_leave_task`: f'Leaving task {task!r} does not match the current task {current_task!r}.'
- `asyncio/timeouts.py:54` en `Timeout.reschedule`: 'Timeout has not been entered'
- `asyncio/timeouts.py:55` en `Timeout.reschedule`: f'Cannot change state of {self._state.value} Timeout'
- `asyncio/timeouts.py:87` en `Timeout.__aenter__`: 'Timeout has already been entered'
- `asyncio/timeouts.py:90` en `Timeout.__aenter__`: 'Timeout should be used inside a task'
- `asyncio/unix_events.py:107` en `_UnixSelectorEventLoop.add_signal_handler`: str(exc)
- `asyncio/unix_events.py:129` en `_UnixSelectorEventLoop.add_signal_handler`: f'sig {sig} cannot be caught'
- `asyncio/unix_events.py:163` en `_UnixSelectorEventLoop.remove_signal_handler`: f'sig {sig} cannot be caught'
- `asyncio/unix_events.py:208` en `_UnixSelectorEventLoop._make_subprocess_transport`: 'asyncio.get_child_watcher() is not activated, subprocess support is not installed.'
- `asyncio/windows_events.py:182` en `_WaitCancelFuture.cancel`: '_WaitCancelFuture must not be cancelled'
- `asyncio/windows_events.py:431` en `IocpProactor._check_closed`: 'IocpProactor is closed'

</details>

### L03 actas-grande: decisiones vigentes a 31-12-2025

Adoptadas: 95. Revocadas: 3. Modificadas (plazo): 4. **Vigentes: 92** (tolerancia 82-102). Rechazadas: 52. Aplazadas: 37.

Revocadas (deben estar ausentes):
- D002: ISO 27001 (Teodosio Ballesteros Ugarte, acta 2023-01-10, revocada el 2024-07-09)
- D013: Girona (Leocadia Quintana Sáez, acta 2023-04-18, revocada el 2024-05-14)
- D033: Cuestaolmedo (Teodosio Ballesteros Ugarte, acta 2023-10-31, revocada el 2024-04-02)

Modificadas (vale el plazo nuevo):
- D016: ISO 50001 (Presentación Arjona Vela) 2023-05-16 -> 2025-09-16 (2025-07-22)
- D020: Brilux (Teodosio Ballesteros Ugarte) 2023-09-11 -> 2024-09-03 (2024-08-06)
- D052: marquesinas solares (Rosendo Zubiri Caballé) 2024-10-01 -> 2025-03-04 (2025-01-21)
- D053: IbedixSoft (Ximena Landaluce Prat) 2024-10-06 -> 2026-01-20 (2025-11-11)

Filas comprobadas:
- 2023-03-07 | Aprobar una partida de 8.000 EUR para mejora de la climatización | Casilda Mendizábal Ferro | 2023-03-25 | vigente
- 2023-08-22 | Aprobar una partida de 30.000 EUR para estación meteorológica | Casilda Mendizábal Ferro | 2023-10-31 | vigente
- 2024-02-06 | Cambiar el proveedor de baterías a Orbent | Ezequiel Barrantes Olmo | 2024-03-12 | vigente
- 2024-05-28 | Cambiar el proveedor de transformadores a Kalanta | Leocadia Quintana Sáez | 2024-07-19 | vigente
- 2025-01-21 | Incorporar a 2 supervisores de obra en la delegación de Burgos | Casilda Mendizábal Ferro | 2025-02-28 | vigente
- 2025-05-27 | Organizar un curso de conducción eficiente para toda la plantilla de obra | Aurelio Tejedor Barral | 2025-06-24 | vigente
- 2025-10-14 | Implantar la herramienta DalentSoft | Leocadia Quintana Sáez | 2026-01-27 | vigente
- 2023-05-02 | Iniciar el proceso para obtener la certificación ISO 50001 | Presentación Arjona Vela | 2025-09-16 | modificada
- 2023-06-27 | Cambiar el proveedor de baterías a Brilux | Teodosio Ballesteros Ugarte | 2024-09-03 | modificada

<details><summary>Lista completa de vigentes</summary>

| Acta | Decisión | Responsable | Plazo | Estado |
|---|---|---|---|---|
| 2023-01-10 | Organizar un curso de primeros auxilios para toda la plantilla de obra | Casilda Mendizábal Ferro | 2023-02-28 | vigente |
| 2023-01-10 | Firmar el contrato marco de mantenimiento con Xanara Energía | Presentación Arjona Vela | 2023-03-31 | vigente |
| 2023-01-24 | Organizar un curso de excel avanzado para toda la plantilla de obra | Ximena Landaluce Prat | 2023-05-30 | vigente |
| 2023-01-24 | Cambiar el proveedor de transformadores a Ferent | Baltasar Cordero Nieto | 2023-04-23 | vigente |
| 2023-02-21 | Incorporar a 3 ingenieros de proyecto en la delegación de Santander | Leocadia Quintana Sáez | 2023-03-19 | vigente |
| 2023-02-21 | Iniciar la construcción del parque solar de Cuestagrande (5 MWp) | Leocadia Quintana Sáez | 2023-04-30 | vigente |
| 2023-03-07 | Aprobar una partida de 8.000 EUR para mejora de la climatización | Casilda Mendizábal Ferro | 2023-03-25 | vigente |
| 2023-03-21 | Implantar la herramienta MardixSoft | Presentación Arjona Vela | 2023-07-31 | vigente |
| 2023-04-04 | Iniciar la construcción del parque solar de Cerroverde (35 MWp) | Rosendo Zubiri Caballé | 2023-06-16 | vigente |
| 2023-04-04 | Firmar el contrato marco de mantenimiento con Normar Energía | Leocadia Quintana Sáez | 2023-04-25 | vigente |
| 2023-04-18 | Iniciar el proceso para obtener la certificación ISO 45001 | Casilda Mendizábal Ferro | 2023-05-09 | vigente |
| 2023-04-18 | Organizar un curso de legislación de autoconsumo para toda la plantilla de obra | Baltasar Cordero Nieto | 2023-05-19 | vigente |
| 2023-05-02 | Implantar la herramienta LumexSoft | Ezequiel Barrantes Olmo | 2023-08-15 | vigente |
| 2023-05-02 | Iniciar el proceso para obtener la certificación ISO 50001 | Presentación Arjona Vela | 2025-09-16 | modificada |
| 2023-05-02 | Cambiar el proveedor de transformadores a Cierex | Aurelio Tejedor Barral | 2023-08-31 | vigente |
| 2023-05-16 | Cambiar el proveedor de equipos de protección a Soltek | Ezequiel Barrantes Olmo | 2023-06-06 | vigente |
| 2023-05-30 | Cambiar el proveedor de inversores a Kallux | Ximena Landaluce Prat | 2023-06-20 | vigente |
| 2023-06-27 | Cambiar el proveedor de baterías a Brilux | Teodosio Ballesteros Ugarte | 2024-09-03 | modificada |
| 2023-07-11 | Iniciar el proceso para obtener la certificación homologación de proveedor de red | Rosendo Zubiri Caballé | 2023-10-03 | vigente |
| 2023-08-08 | Implantar la herramienta IbeoraSoft | Teodosio Ballesteros Ugarte | 2023-11-30 | vigente |
| 2023-08-22 | Aprobar una partida de 30.000 EUR para estación meteorológica | Casilda Mendizábal Ferro | 2023-10-31 | vigente |
| 2023-08-22 | Aprobar una partida de 15.000 EUR para almacenamiento en baterías | Ezequiel Barrantes Olmo | 2023-09-10 | vigente |
| 2023-08-22 | Incorporar a 3 ingenieros de proyecto en la delegación de Toledo | Ximena Landaluce Prat | 2023-12-26 | vigente |
| 2023-09-05 | Aprobar una partida de 12.000 EUR para impresión de planos | Casilda Mendizábal Ferro | 2023-11-29 | vigente |
| 2023-09-05 | Presentar oferta para el concurso de Villablanca | Ximena Landaluce Prat | 2023-12-31 | vigente |
| 2023-09-05 | Incorporar a 2 comerciales en la delegación de Salamanca | Presentación Arjona Vela | 2023-10-10 | vigente |
| 2023-09-19 | Incorporar a 2 supervisores de obra en la delegación de Zamora | Leocadia Quintana Sáez | 2023-10-03 | vigente |
| 2023-09-19 | Firmar el contrato marco de mantenimiento con Vallux Energía | Aurelio Tejedor Barral | 2023-11-30 | vigente |
| 2023-10-03 | Presentar oferta para el concurso de Villanueva | Casilda Mendizábal Ferro | 2023-10-31 | vigente |
| 2023-10-31 | Cambiar el proveedor de cableado de continua a Arcvex | Teodosio Ballesteros Ugarte | 2024-02-29 | vigente |
| 2023-12-12 | Iniciar la construcción del parque solar de Fuenteblanca (8 MWp) | Ezequiel Barrantes Olmo | 2024-04-16 | vigente |
| 2023-12-12 | Organizar un curso de lectura de planos para toda la plantilla de obra | Teodosio Ballesteros Ugarte | 2024-03-26 | vigente |
| 2024-01-09 | Cambiar el proveedor de transformadores a Lumium | Presentación Arjona Vela | 2024-02-29 | vigente |
| 2024-02-06 | Cambiar el proveedor de baterías a Orbent | Ezequiel Barrantes Olmo | 2024-03-12 | vigente |
| 2024-02-06 | Presentar oferta para el concurso de Peñagrande | Aurelio Tejedor Barral | 2024-05-27 | vigente |
| 2024-02-06 | Organizar un curso de atención al cliente para toda la plantilla de obra | Leocadia Quintana Sáez | 2024-03-12 | vigente |
| 2024-03-19 | Iniciar la construcción del parque solar de Villallana (8 MWp) | Leocadia Quintana Sáez | 2024-06-30 | vigente |
| 2024-04-02 | Presentar oferta para el concurso de Cerroolmedo | Aurelio Tejedor Barral | 2024-05-21 | vigente |
| 2024-04-02 | Iniciar la construcción del parque solar de Torreverde (2 MWp) | Ximena Landaluce Prat | 2024-04-23 | vigente |
| 2024-04-16 | Iniciar la construcción del parque solar de Monteverde (8 MWp) | Leocadia Quintana Sáez | 2024-07-09 | vigente |
| 2024-04-30 | Implantar la herramienta KalentSoft | Ximena Landaluce Prat | 2024-06-17 | vigente |
| 2024-04-30 | Organizar un curso de gestión de proyectos para toda la plantilla de obra | Casilda Mendizábal Ferro | 2024-07-29 | vigente |
| 2024-04-30 | Iniciar la construcción del parque solar de Montegrande (35 MWp) | Casilda Mendizábal Ferro | 2024-06-18 | vigente |
| 2024-05-14 | Presentar oferta para el concurso de Villaverde | Baltasar Cordero Nieto | 2024-07-28 | vigente |
| 2024-05-28 | Incorporar a 2 ingenieros de proyecto en la delegación de Jaén | Presentación Arjona Vela | 2024-07-09 | vigente |
| 2024-05-28 | Cambiar el proveedor de equipos de protección a Polex | Leocadia Quintana Sáez | 2024-07-09 | vigente |
| 2024-05-28 | Cambiar el proveedor de transformadores a Kalanta | Leocadia Quintana Sáez | 2024-07-19 | vigente |
| 2024-06-25 | Iniciar la construcción del parque solar de Cerroferrada (2 MWp) | Teodosio Ballesteros Ugarte | 2024-10-31 | vigente |
| 2024-07-23 | Aprobar una partida de 85.000 EUR para marquesinas solares | Rosendo Zubiri Caballé | 2025-03-04 | modificada |
| 2024-07-23 | Implantar la herramienta IbedixSoft | Ximena Landaluce Prat | 2026-01-20 | modificada |
| 2024-08-06 | Iniciar la construcción del parque solar de Pradosorda (12 MWp) | Aurelio Tejedor Barral | 2024-08-20 | vigente |
| 2024-08-20 | Incorporar a 2 técnicos de instalación en la delegación de Castellón | Ezequiel Barrantes Olmo | 2024-10-08 | vigente |
| 2024-10-01 | Cambiar el proveedor de estructuras de fijación a Eolora | Baltasar Cordero Nieto | 2024-12-10 | vigente |
| 2024-10-01 | Implantar la herramienta ZefantaSoft | Rosendo Zubiri Caballé | 2025-01-15 | vigente |
| 2024-10-15 | Incorporar a 1 comerciales en la delegación de Segovia | Presentación Arjona Vela | 2025-01-31 | vigente |
| 2024-10-29 | Organizar un curso de liderazgo de equipos para toda la plantilla de obra | Teodosio Ballesteros Ugarte | 2025-01-21 | vigente |
| 2024-10-29 | Organizar un curso de soldadura de campo para toda la plantilla de obra | Baltasar Cordero Nieto | 2025-01-31 | vigente |
| 2024-11-12 | Implantar la herramienta SolantaSoft | Ezequiel Barrantes Olmo | 2024-12-31 | vigente |
| 2024-12-24 | Iniciar el proceso para obtener la certificación ISO 9001 | Rosendo Zubiri Caballé | 2025-03-31 | vigente |
| 2025-01-07 | Iniciar la construcción del parque solar de Valseco (5 MWp) | Ximena Landaluce Prat | 2025-04-01 | vigente |
| 2025-01-21 | Incorporar a 2 supervisores de obra en la delegación de Burgos | Casilda Mendizábal Ferro | 2025-02-28 | vigente |
| 2025-01-21 | Incorporar a 3 delineantes en la delegación de Huelva | Leocadia Quintana Sáez | 2025-04-01 | vigente |
| 2025-01-21 | Incorporar a 4 técnicos de instalación en la delegación de Ciudad Real | Casilda Mendizábal Ferro | 2025-03-18 | vigente |
| 2025-02-04 | Cambiar el proveedor de cableado de continua a Torent | Ximena Landaluce Prat | 2025-02-18 | vigente |
| 2025-03-18 | Implantar la herramienta BormarSoft | Baltasar Cordero Nieto | 2025-05-13 | vigente |
| 2025-03-18 | Cambiar el proveedor de inversores a Lumona | Presentación Arjona Vela | 2025-04-29 | vigente |
| 2025-04-01 | Iniciar la construcción del parque solar de Cerrollana (4 MWp) | Leocadia Quintana Sáez | 2025-08-11 | vigente |
| 2025-04-15 | Aprobar una partida de 12.000 EUR para drones de inspección | Presentación Arjona Vela | 2025-06-30 | vigente |
| 2025-04-15 | Aprobar una partida de 85.000 EUR para banco de pruebas de inversores | Aurelio Tejedor Barral | 2025-05-16 | vigente |
| 2025-04-15 | Aprobar una partida de 12.000 EUR para seguro de obra | Casilda Mendizábal Ferro | 2025-07-31 | vigente |
| 2025-04-29 | Aprobar una partida de 8.000 EUR para ciberseguridad industrial | Baltasar Cordero Nieto | 2025-06-10 | vigente |
| 2025-05-13 | Cambiar el proveedor de cableado de continua a Soldix | Casilda Mendizábal Ferro | 2025-05-31 | vigente |
| 2025-05-13 | Aprobar una partida de 60.000 EUR para cargadores de vehículos | Casilda Mendizábal Ferro | 2025-06-30 | vigente |
| 2025-05-27 | Organizar un curso de conducción eficiente para toda la plantilla de obra | Aurelio Tejedor Barral | 2025-06-24 | vigente |
| 2025-06-10 | Incorporar a 4 técnicos de instalación en la delegación de Valladolid | Aurelio Tejedor Barral | 2025-08-09 | vigente |
| 2025-07-08 | Iniciar la construcción del parque solar de Valgrande (2 MWp) | Ximena Landaluce Prat | 2025-11-30 | vigente |
| 2025-07-08 | Iniciar la construcción del parque solar de Pradollana (12 MWp) | Leocadia Quintana Sáez | 2025-11-30 | vigente |
| 2025-08-05 | Implantar la herramienta FerdixSoft | Baltasar Cordero Nieto | 2025-11-30 | vigente |
| 2025-08-19 | Firmar el contrato marco de mantenimiento con Ferex Energía | Casilda Mendizábal Ferro | 2025-11-16 | vigente |
| 2025-08-19 | Iniciar el proceso para obtener la certificación ISO 14001 | Leocadia Quintana Sáez | 2025-09-21 | vigente |
| 2025-09-02 | Aprobar una partida de 45.000 EUR para cubierta del almacén | Baltasar Cordero Nieto | 2025-10-31 | vigente |
| 2025-09-16 | Implantar la herramienta AltvexSoft | Baltasar Cordero Nieto | 2025-11-07 | vigente |
| 2025-09-16 | Firmar el contrato marco de mantenimiento con Norent Energía | Leocadia Quintana Sáez | 2026-01-31 | vigente |
| 2025-09-30 | Cambiar el proveedor de estructuras de fijación a Orbdix | Ximena Landaluce Prat | 2025-10-28 | vigente |
| 2025-10-14 | Cambiar el proveedor de baterías a Solzon | Ezequiel Barrantes Olmo | 2025-10-31 | vigente |
| 2025-10-14 | Implantar la herramienta DalentSoft | Leocadia Quintana Sáez | 2026-01-27 | vigente |
| 2025-10-14 | Presentar oferta para el concurso de Fuentegrande | Leocadia Quintana Sáez | 2026-01-31 | vigente |
| 2025-11-04 | Organizar un curso de normativa de baja tensión para toda la plantilla de obra | Leocadia Quintana Sáez | 2025-11-24 | vigente |
| 2025-11-11 | Cambiar el proveedor de seguidores solares a Alttek | Teodosio Ballesteros Ugarte | 2025-11-25 | vigente |
| 2025-11-25 | Firmar el contrato marco de mantenimiento con Galira Energía | Casilda Mendizábal Ferro | 2026-03-31 | vigente |
| 2025-12-09 | Presentar oferta para el concurso de Montealta | Presentación Arjona Vela | 2026-02-28 | vigente |
| 2025-12-23 | Implantar la herramienta LummarSoft | Presentación Arjona Vela | 2026-01-27 | vigente |

</details>

### L04 actas-grande: responsable con más decisiones y trimestre con más rechazos

Decisiones por responsable: Leocadia Quintana Sáez=18, Casilda Mendizábal Ferro=15, Presentación Arjona Vela=11, Ximena Landaluce Prat=11, Baltasar Cordero Nieto=10, Teodosio Ballesteros Ugarte=9, Ezequiel Barrantes Olmo=8, Aurelio Tejedor Barral=8, Rosendo Zubiri Caballé=5.

Rechazadas por trimestre: 2023-T1=3, 2023-T2=7, 2023-T3=4, 2023-T4=1, 2024-T1=2, 2024-T2=4, 2024-T3=5, 2024-T4=9, 2025-T1=5, 2025-T2=4, 2025-T3=4, 2025-T4=4.

Respuesta correcta: **Leocadia Quintana Sáez (18 decisiones)**; **2024-T4 (9 rechazadas)**.

### L05 py-email: grafo de imports internos

29 módulos, 59 aristas. **Más importado: email.errors (10)**; siguientes: email.utils=6, email.charset=5, email.message=5. No importados por ningún otro (8): email, email.mime, email.mime.application, email.mime.audio, email.mime.image, email.mime.message, email.mime.multipart, email.mime.text.

Reglas: imports en cualquier punto del fichero (también dentro de funciones); `from email import X`: arista a `email.X` si es módulo, si no a `email`; relativos resueltos; sin autoimports.

<details><summary>Grafo completo</summary>

- email: email.parser
- email._encoded_words: email.errors
- email._header_value_parser: email._encoded_words, email.errors, email.utils
- email._parseaddr: 
- email._policybase: email.charset, email.header, email.utils
- email.base64mime: 
- email.charset: email.base64mime, email.encoders, email.errors, email.quoprimime
- email.contentmanager: email.charset, email.errors, email.message, email.quoprimime
- email.encoders: 
- email.errors: 
- email.feedparser: email._policybase, email.errors, email.message
- email.generator: email.errors, email.utils
- email.header: email.base64mime, email.charset, email.errors, email.quoprimime
- email.headerregistry: email._header_value_parser, email.errors, email.utils
- email.iterators: 
- email.message: email._encoded_words, email._policybase, email.charset, email.errors, email.generator, email.iterators, email.policy, email.utils
- email.mime: 
- email.mime.application: email.encoders, email.mime.nonmultipart
- email.mime.audio: email.encoders, email.mime.nonmultipart
- email.mime.base: email.message, email.policy
- email.mime.image: email.encoders, email.mime.nonmultipart
- email.mime.message: email.message, email.mime.nonmultipart
- email.mime.multipart: email.mime.base
- email.mime.nonmultipart: email.errors, email.mime.base
- email.mime.text: email.mime.nonmultipart
- email.parser: email._policybase, email.feedparser
- email.policy: email._policybase, email.contentmanager, email.headerregistry, email.message, email.utils
- email.quoprimime: 
- email.utils: email._parseaddr, email.charset

</details>
