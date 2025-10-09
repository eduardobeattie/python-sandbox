docker build -t sandbox_executor:latest ./executor
docker build -t sandbox_dispatcher:latest ./dispatcher
docker build -t blob_storage:latest ./blob_storage

docker run -d \
  --name blob_storage \
  --rm \
  -p 127.0.0.1:8081:80 \
  blob_storage:latest

docker volume create sandbox_volume
docker run --rm \
  --mount src=sandbox_volume,dst=/tasks \
  alpine mkdir -p /tasks/1

docker network create --internal sandbox_network
docker run -d \
  --name sandbox_executor_1 \
  --rm \
  --network=sandbox_network \
  --memory="512m" \
  --cpus="1" \
  --pids-limit=20 \
  --read-only \
  --cap-drop=ALL \
  --security-opt="no-new-privileges=true" \
  --mount type=volume,source=sandbox_volume,dst=/task,volume-subpath=1,readonly \
  sandbox_executor:latest

docker create --name sandbox_dispatcher \
  --rm \
  --mount type=volume,source=sandbox_volume,dst=/tasks \
  -p 127.0.0.1:8080:80 \
  sandbox_dispatcher:latest
docker network connect sandbox_network sandbox_dispatcher

docker start sandbox_dispatcher
