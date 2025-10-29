# Sistema de Escritorio Remoto para Soporte — Documentación de Proyecto

**Propósito:** Diseñar e implementar un sistema de escritorio remoto accesible por Internet (estilo Splashtop) para que el equipo de TI pueda brindar soporte remoto a ~100 PCs. Debe ser seguro, escalable, auditable y fácil de mantener.

---

## 1. Resumen ejecutivo

Crearás una solución compuesta por: un **agente** instalado en cada PC cliente, un **cliente/visor** para el personal de soporte (web o app de escritorio), y una **infraestructura de backend** (signalling, autenticación, base de datos, TURN relay opcional) que permita conexiones seguras con NAT traversal. La prioridad es seguridad: cifrado de extremo a extremo cuando sea posible, autenticación fuerte, control de accesos (RBAC), y registro/auditoría exhaustiva.

---

## 2. Requisitos

### 2.1 Requisitos funcionales
- Conexión remota a PCs a través de Internet.
- Visualización de escritorio en tiempo real (baja latencia).
- Control remoto (ratón/teclado), transferencia de archivos, chat y copia de portapapeles.
- Autenticación del técnico con MFA y roles (soporte 1, soporte 2, admin).
- Capacidad de configurar sesiones desatendidas (start-on-boot agent con clave) y sesiones con consentimiento (solicitud de acceso del usuario).
- Relay (TURN) para conexiones donde no hay STUN/NAT hole punching.
- Registro de sesiones (quién, cuándo, duración, comandos importantes).
- Mecanismo para actualizar el agente automáticamente y de forma segura.

### 2.2 Requisitos no funcionales
- Soporte concurrente objetivo: 20-30 conexiones activas simultáneas (para 100 PCs totales). Diseño escalable para crecer.
- Latencia baja (dependiente de la red); priorizar compresión y codecs eficientes.
- Alta disponibilidad para servicios críticos (signalling, autenticación, TURN).
- Cumplimiento de buenas prácticas de seguridad (TLS 1.2+, cifrado AEAD, protección contra replay, logging inmutable mínimo).
- Mínimo impacto en los hosts (bajo uso CPU/memoria cuando está idle).

---

## 3. Arquitectura general (visión)

```
[Técnico/Viewer (web o app)] <---WebRTC---> [Signalling Server (auth + signalling)]
                                           \
                                            \---> [TURN server(s)]

[Agent en PC] --- WebRTC / Secure channel ---> [Signalling Server]

Infraestructura adicional: Database (Postgres), Redis (pub/sub, sesiones), Object Storage (archivos transferidos opcionales), Logging/Audit (ELK/Prometheus+Grafana), CI/CD, Sentry.
```

**Puntos clave:**
- La transmisión idealmente usa **WebRTC** (RTP/DTLS/SRTP) por su cifrado nativo y gestión de NAT.
- Un **signalling server** (websocket + REST) coordina el intercambio de SDP/ICE y maneja la autenticación y autorización.
- **TURN server** (coturn) para relay cuando el peer-to-peer directo falla.
- **Agents** inician conexión con el signalling server en cuanto arrancan (mantenimiento de conexión segura).
- El signalling server no debe retransmitir la gran cantidad de datos de pantalla (salvo fallback), su función es orquestar.

---

## 4. Componentes detallados

### 4.1 Agent (host)
**Funciones:**
- Ejecuta en arranque como servicio/daemon.
- Captura la pantalla (framebuffer o APIs OS), envía audio opcional, escucha comandos remotos.
- Controla teclado/ratón (bloqueable por políticas).
- Soporta permisos: modo desatendido (con token local) o modo con confirmación de usuario.
- Actualización automática firmada (firmar binarios y validar firma antes de instalar).

**Tecnologías recomendadas por plataforma:**
- Windows: Win32 APIs, Desktop Duplication API (DXGI) para captura; pywin32/C# para control.
- macOS: AVFoundation / ScreenCaptureKit.
- Linux: X11 (xrandr/x11grab) o Wayland (wlroots APIs o PipeWire).

**Seguridad del agent:**
- Ejecutar con mínimos privilegios necesarios.
- Almacenamiento seguro de claves (Windows: DPAPI, macOS: Keychain, Linux: keyring/gnome-keyring).
- Comunicación TLS mutual opcional (mTLS) o tokens temporales firmados.

### 4.2 Signalling & Authentication Server
**Funciones:**
- Auth vía SSO/LDAP/AD o local (con MFA como OTP/DUO/Password + U2F).
- Generación y verificación de tokens efímeros (JWT con expiración corta) para sesiones.
- WebSocket endpoints para intercambio de mensajes de signalling (SDP, ICE candidates).
- API REST para inventario de agentes, administración, logs y sesiones.

**Tecnologías sugeridas:**
- Backend: Django + Django REST Framework + Channels (websockets), o Node.js con Express + ws/socket.io.
- Cache/pubsub: Redis.
- Base de datos: PostgreSQL.

### 4.3 TURN Server (coturn)
- Implementar coturn para relay de medios.
- Configurar autenticación basada en long-term credentials (usuario/clave o REST API para credenciales dinámicas).
- Asegurar la alta disponibilidad (múltiples instancias detrás de balanceador).

### 4.4 Cliente/Viewer
- Interfaz web (WebRTC en navegador) o app nativa (Electron o Qt) si necesitas más permisos.
- Debe mostrar lista de agentes, estado en línea, pedir permiso cuando haga falta, y un visor con opciones: control, solo ver, transferir archivos, chat, grabar sesión.

### 4.5 Persistencia y Logs
- PostgreSQL: inventario de agentes, usuarios, roles, configuración.
- Object store (S3 compatible): logs de transferencia de archivos, grabaciones de sesiones si se requiere.
- ELK stack (Elasticsearch + Logstash + Kibana) o Loki + Grafana para logs y búsqueda.
- Sentry para errores de la aplicación.

### 4.6 Observabilidad y métricas
- Prometheus para métricas (latencia, fps, bitrate, concurrencia).
- Grafana para dashboards y alertas.
- Alertas: uso CPU en hosts, fallos de conexión, errores de autenticación anómalos.

---

## 5. Seguridad (detallado)

### 5.1 Transporte
- TLS 1.2+ con preferencia 1.3 en todos los endpoints Externos.
- WebRTC usa DTLS/SRTP para cifrado de medios.
- Para signalling, usar WSS (WebSocket sobre TLS) o HTTPS.

### 5.2 Autenticación y Autorización
- Usuarios TI con **MFA obligatorio**.
- Roles (RBAC): `viewer`, `support`, `admin`.
- Tokens efímeros para sesiones (lifetime corto, p. ej. 5-15 min).
- Integración con SSO (SAML/OIDC/LDAP/Active Directory) si existe.

### 5.3 Control de acceso en los agents
- Modalidades: **desatendido** (trusted) y **con consentimiento**.
- Política para acciones sensibles: pedir confirmación local para elevar privilegios o ejecutar comandos con privilegios.
- Lista blanca / lista negra de aplicaciones o comandos a bloquear.

### 5.4 Auditoría y Replay-proof logs
- Registrar cada sesión: ID de sesión, técnico, agente, IPs, start/stop, duración, acciones (ej. transferencias, cambios de privilegios).
- Guardar hashes y firmas de logs si se requiere integridad (por ejemplo, usar WORM storage o firma HMAC acumulativa).

### 5.5 Actualizaciones y firma de builds
- Firmar las actualizaciones del agent con clave privada. El agent verifica firma antes de aplicar.
- Distribución segura: descargas vía HTTPS y validación de checksum + firma.

### 5.6 Endpoints y firewall
- Abrir puertos mínimos:
  - HTTP(S): 80/443 para signalling (redirigir a 443).
  - WebSocket sobre TLS: 443.
  - coturn: UDP/TCP 3478 (STUN), TCP/UDP 5349 (TURN over TLS) — confirmar según coturn config.
- Aconsejar NAT/Firewall rules: allow outbound UDP/TCP para WebRTC y TURN desde agentes.
- No requerir puertos entrantes en clientes (agente hace conexión saliente al servidor de signalling), excepto si decides habilitar conexiones entrantes específicas.

### 5.7 Protección contra amenazas internas
- Principio de menor privilegio en cuentas de soporte.
- Revisión periódica de accesos y logs.
- Break-glass account control y tracking.

---

## 6. Escalabilidad y dimensionamiento

### 6.1 Estimación inicial
- Usuarios totales: 100 PCs.
- Concurrencia objetivo: 20-30 sesiones simultáneas.

**Recomendación de recursos (nube / VPS):**
- Signalling/API servers: 2x small/medium (tamaño según proveedor, p.ej. 2 vCPU / 4 GB RAM) en modo HA detrás de LB.
- TURN servers: 2x instances (cada una con buena banda 1 Gbps), especialmente si media pasa por relays.
- PostgreSQL: managed DB o 1 primary + 1 replica (2 vCPU+, 8-16 GB RAM) según crecimiento.
- Redis: 1-2 instances (4 GB+).
- Storage: S3 para objetos.

### 6.2 Autoscaling
- Escalar workers/signalling según métricas WebSocket concurrentes.
- Autoscale coturn basado en CPU/bytes transferidos o balanceo por DNS/GW.

### 6.3 Optimización del ancho de banda
- Usar codecs eficientes (VP8/VP9/AV1 dependiendo soporte) y adaptative bitrate.
- Permitir ajuste de resolución (720p/480p/320p) y FPS según la necesidad.

---

## 7. Diseño de la experiencia de usuario (UX)

- Pantalla principal del viewer: lista de agentes online, búsqueda/etiquetas, filtros (por ubicación, departamento, estado).
- Estado del agente: online, idle, en sesión, con alerta de problemas.
- Modal de conexión: mostrar consentimiento del usuario, permiso para escalada, checkbox para "Recordar dispositivo".
- Barra de herramientas en sesión: controlar calidad (calidad/velocidad), enviar archivos, tomar screenshot, grabar sesión (opcional), enviar comandos predefinidos.

---

## 8. Desarrollo y stack tecnológico recomendado

- **Backend**: Django + Django REST Framework + Channels (WebSockets) OR Node.js + Express + Socket.IO.
- **DB**: PostgreSQL.
- **Cache / PubSub**: Redis.
- **TURN**: coturn.
- **Frontend**: React para web (WebRTC) + Tailwind / diseño corporativo; o Electron para app de escritorio.
- **Containerización**: Docker; orquestador: Docker Compose (PoC) / Kubernetes (producción si se espera escalar más allá).
- **CI/CD**: GitHub Actions / GitLab CI: tests, build, firma de artefactos, despliegue.
- **Observabilidad**: Prometheus + Grafana; Loki/ELK para logs.
- **Sentry** para errores.

---

## 9. Plan de implementación (fases)

1. **PoC (2-4 semanas)**
   - Probar flujo WebRTC entre un agent y un viewer en la misma red.
   - Implementar signalling mínimo (WebSocket) y un agent simple que capture pantalla y envíe frames.
   - Prueba con un TURN público o local.

2. **MVP (4-8 semanas)**
   - Backend completo (auth, inventario, websockets), agente funcional con control básico, viewer en web.
   - Logging básico y persistencia en DB.
   - Despliegue inicial en un entorno cloud de prueba.

3. **Seguridad y Harden (2-4 semanas)**
   - MFA, firma de actualizaciones, HSM/keystore para claves.
   - Auditoría y almacenamiento seguro de logs.

4. **Producción y escalado (2-4 semanas)**
   - Alta disponibilidad (LB, replicas), coturn redundantes, backup DB.
   - Monitorización y alertas.

5. **Mejoras UX y features (continuo)**
   - Transferencia de archivos eficiente, grabación de sesiones, integración SSO, políticas avanzadas.

---

## 10. Checklist de seguridad mínima antes de producción
- [ ] TLS 1.2+ (preferible 1.3) en todos los endpoints.
- [ ] TURN configurado con credenciales seguras y lista de IPs permitidas si procede.
- [ ] MFA para todas las cuentas de soporte.
- [ ] Firma de builds del agent y validación en el host.
- [ ] Auditoría de logs (retención y cifrado según políticas).
- [ ] Pruebas de penetración enfocadas en signalling y flujo de autenticación.
- [ ] Política de actualizaciones y rollback.

---

## 11. Operaciones y mantenimiento
- Backups diarios de la DB y configuración mensual del servidor.
- Ronda de revisiones semanales: fallos, tickets, sesiones.
- Actualizaciones del agente con ventanas de mantenimiento y notificación previa.
- Procedimiento de incident response: cómo revocar tokens, bloquear agentes comprometidos y acceso de cuentas.

---

## 12. Recomendaciones finales y próximos pasos
1. Empezar por un PoC WebRTC local para validar captura y control.
2. Desplegar un coturn de pruebas para reproducir escenarios NAT difíciles.
3. Diseñar el esquema de roles y la integración SSO si existe AD/LDAP.
4. Definir política de grabación de sesiones (privacidad/legal) y retention.
5. Planear una auditoría/penetration test antes de abrir al público/Internet.

---

### Anexos rápidos
- **Puertos importantes:** 443 (HTTPS/WSS), 3478/5349 (STUN/TURN), puertos para administración (SSH 22 - restringir por IP).
- **Formatos de tokens:** JWT con `kid`, exp corto y firma RS256.
- **Codec recomendados:** VP8/VP9 o H.264 si licencias son un problema; negociar según cliente.

-