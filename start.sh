set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

BACKEND_DIR="$PROJECT_DIR/backend"
FRONTEND_DIR="$PROJECT_DIR/frontend"

cleanup() {
    echo ""
    echo "Остановка проекта..."

    kill "$BACKEND_PID" "$FRONTEND_PID" 2>/dev/null || true

    wait "$BACKEND_PID" "$FRONTEND_PID" 2>/dev/null || true

    echo "Проект остановлен."
}

echo "================================"
echo "       ЗАПУСК HOBBY-SHELF"
echo "================================"

echo "[1/3] Запуск PostgreSQL..."
cd "$BACKEND_DIR"
docker compose up -d

if [ ! -f "$BACKEND_DIR/.venv/bin/activate" ]; then
    echo "Ошибка: виртуальное окружение backend/.venv не найдено."
    exit 1
fi

if [ ! -d "$FRONTEND_DIR/node_modules" ]; then
    echo "Ошибка: frontend/node_modules не найден."
    echo "Выполни: cd frontend && npm ci"
    exit 1
fi

echo "[2/3] Запуск FastAPI..."
cd "$BACKEND_DIR"

source .venv/bin/activate

uvicorn app.main:app --reload &
BACKEND_PID=$!

echo "[3/3] Запуск React..."
cd "$FRONTEND_DIR"

npm run dev -- --host 0.0.0.0 &
FRONTEND_PID=$!

trap cleanup EXIT INT TERM

echo ""
echo "================================"
echo "       HOBBY-SHELF ЗАПУЩЕН"
echo "================================"
echo "Frontend: http://localhost:5173"
echo "Backend:  http://localhost:8000"
echo "Swagger:  http://localhost:8000/docs"
echo ""
echo "Для остановки нажми Ctrl+C"

wait