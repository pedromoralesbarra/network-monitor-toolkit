# Network Monitor Toolkit

Herramienta de portafolio en Python para monitorear redes, IPs, dominios, puertos TCP y servicios HTTP/HTTPS. Incluye CLI, API con FastAPI, SQLite, reportes Markdown, pruebas automaticas, auditoria de dependencias y controles de seguridad basicos.

## Funcionalidades

- Monitoreo DNS para validar IPs y dominios.
- Monitoreo de puertos TCP.
- Monitoreo HTTP/HTTPS con codigo de estado.
- CLI para ejecutar monitoreos desde terminal.
- Panel web local en `/app`.
- API REST con documentacion interactiva en `/docs`.
- SQLite para guardar historico de monitoreos.
- Reportes Markdown generados en `reports/`.
- API key opcional con cabecera `X-API-Key`.
- Tests automatizados con Pytest.
- GitHub Actions, Dependabot y `pip-audit`.

## Tecnologias

- Python 3.12
- FastAPI
- SQLite
- httpx
- Pydantic
- Pytest
- GitHub Actions

## Estructura

```text
network-monitor-toolkit/
├── app/
│   ├── cli.py
│   ├── database.py
│   ├── main.py
│   ├── monitor.py
│   ├── reporting.py
│   ├── repository.py
│   ├── schemas.py
│   └── security.py
├── tests/
├── examples/
├── .github/workflows/tests.yml
├── .github/dependabot.yml
├── .env.example
├── .gitignore
├── README.md
├── SECURITY.md
├── requirements.txt
└── requirements-dev.txt
```

## Instalacion

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

## Uso con CLI

Verificar resolucion DNS:

```powershell
python -m app.cli check --type dns --target localhost --name "dns local"
```

Verificar puerto TCP:

```powershell
python -m app.cli check --type tcp --target 8.8.8.8 --port 53 --name "dns tcp"
```

Verificar HTTP/HTTPS:

```powershell
python -m app.cli check --type http --target example.com --scheme https --path / --name "web check"
```

Listar monitoreos guardados:

```powershell
python -m app.cli list
```

Imprimir reporte Markdown:

```powershell
python -m app.cli report RUN_ID
```

## Uso con API

Ejecutar API:

```powershell
python -m uvicorn app.main:app --reload --port 8020
```

Abrir documentacion:

```text
http://127.0.0.1:8020/docs
```

Abrir panel web:

```text
http://127.0.0.1:8020/app
```

Crear monitoreo:

```text
POST /checks
```

Ejemplo de body:

```json
{
  "name": "local network check",
  "timeout_seconds": 3,
  "targets": [
    {"host": "localhost", "check_type": "dns"},
    {"host": "example.com", "check_type": "http", "scheme": "https", "path": "/"},
    {"host": "8.8.8.8", "check_type": "tcp", "port": 53}
  ]
}
```

Endpoints principales:

```text
GET  /health
GET  /target-types
POST /checks
GET  /runs
GET  /runs/{run_id}
GET  /runs/{run_id}/report
GET  /runs/{run_id}/report.md
```

## Variables de entorno

Puedes copiar `.env.example` como referencia:

```text
NETWORK_MONITOR_DB_PATH=data/network_monitor.db
NETWORK_MONITOR_API_KEY=
```

Para proteger la API:

```powershell
$env:NETWORK_MONITOR_API_KEY="cambia-este-valor"
```

Luego envia la cabecera:

```text
X-API-Key: cambia-este-valor
```

Si `NETWORK_MONITOR_API_KEY` no esta definida, la API funciona sin autenticacion para uso local.

## Seguridad

- No hay contrasenas ni tokens en el codigo.
- Los secretos se leen desde variables de entorno.
- La API puede protegerse con `X-API-Key`.
- Las entradas se validan con Pydantic.
- No se ejecutan comandos del sistema para monitorear.
- SQLite usa consultas parametrizadas.
- Los reportes se escriben solo en `reports/`.
- `.env`, `data/`, `reports/`, bases SQLite y caches estan ignorados por Git.
- CI ejecuta `pip-audit` sobre dependencias de runtime y desarrollo.
- Dependabot revisa dependencias y GitHub Actions semanalmente.

## Ejecutar pruebas

```powershell
python -m pytest
```

## Auditoria de dependencias

```powershell
python -m pip_audit -r requirements.txt
python -m pip_audit -r requirements-dev.txt
```

## Por que sirve para portafolio

Este proyecto demuestra backend con FastAPI, herramientas CLI, monitoreo de red, persistencia con SQLite, reportes, validacion de entradas, seguridad basica, pruebas automatizadas y CI/CD con GitHub Actions.
