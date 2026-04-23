DEV_CONTAINER="bot_dev"
PROD_CONTAINER="bot_prod"

ENV=${1:-dev}        
ACTION=${2:-start}   

detect_env() {
    RUNNING_CONTAINER=$(docker ps --filter "name=bot_" --format "{{.Names}}" | head -n1)
    if [[ -z "$RUNNING_CONTAINER" ]]; then
        echo "No running bot container detected. Defaulting to dev."
        echo "dev"
    else
        if [[ "$RUNNING_CONTAINER" == "$DEV_CONTAINER" ]]; then
            echo "dev"
        else
            echo "prod"
        fi
    fi
}

start_env() {
    if [[ "$1" == "prod" ]]; then
        echo "Starting production environment..."
        docker compose -f compose.yaml up -d
    else
        echo "Starting development environment with hot-reload..."
        docker compose -f compose.yaml -f compose.override.yaml up --watch
    fi
}

rebuild_env() {
    TARGET_ENV="$1"
    if [[ "$TARGET_ENV" == "prod" ]]; then
        echo "Rebuilding production container..."
        docker compose -f compose.yaml build
    else
        echo "Rebuilding development container..."
        docker compose -f compose.yaml -f compose.override.yaml build
    fi
}

stop_all() {
    echo "Stopping all containers..."
    docker compose down
}

case "$ACTION" in
    start)
        start_env "$ENV"
        ;;
    rebuild)
        if [[ -z "$1" ]]; then
            ENV=$(detect_env)
        fi
        rebuild_env "$ENV"
        ;;
    stop)
        stop_all
        ;;
    *)
        echo "Usage: $0 [dev|prod] [start|rebuild|stop]"
        exit 1
        ;;
esac
