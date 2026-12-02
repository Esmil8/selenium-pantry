#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CRUD_DIR="${CRUD_DIR:-/home/esmil/Documentos/Task/crud-gitflow-tarea}"

if [[ ! -d "$CRUD_DIR/Frontend" ]]; then
  echo "No se encontró el proyecto CRUD en: $CRUD_DIR" >&2
  exit 1
fi

echo "Compilando frontend del CRUD..."
(cd "$CRUD_DIR/Frontend" && npm run build)

echo "Ejecutando pruebas Selenium..."
cd "$PROJECT_DIR"
python3 -m pytest "$@"
