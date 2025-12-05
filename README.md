# Python safe sandbox
_A safe environment for running untrusted Python code, built with Docker_

![screenshot](screenshot.png)

Allowing LLM agents to run code can greatly enhance their capabilities, for example by allowing them to analyse data. However, a safe environment is required to execute this code, as untrusted code could potentially damage the system or expose sensitive information. This project provides a safe environment for running untrusted Python code, built with Docker.

## Usage and API

The `run.sh` script will build and launch all the required containers, the volume, and the network. A simple front-end to demo the sandbox may then be accessed at `http://localhost:8080`. The `cleanup.sh` script stops the containers and removes the volume and network.

The sandbox provides a simple HTTP API to run Python scripts, exposed by default at `http://localhost:8080/run`:

### `POST /run`

Executes a Python script in a sandboxed environment.

**Request Body** (JSON):

*   `script` (string, required): The Python script code to execute.
*   `files` (list of strings, optional): A list of URLs to files that should be downloaded and made available to the script. The files will be placed in a `data` directory relative to the script's execution path (e.g., `./data/filename.ext`).

**Response** (JSON):

*   `output` (string): The standard output and standard error combined from the script execution.

**Example:**

```bash
curl -X POST -H "Content-Type: application/json" -d '{
  "script": "import os; print(os.listdir(\"./data\"))",
  "files": ["http://example.com/data.csv"]
}' http://localhost:8080/run
```

## Restrictions

The sandbox environment has no internet access or the ability to write any files. Furthermore it is provided with limited resources: by default it is allocated 512MB of memory, 1 CPU core, and a maximum of 20 processes. Attempting to overcome these restrictions at worst leads to the container freezing, as can be tested with the examples on the front-end.

There is currently no mechanism in place to detect these freezes or restart the containers automatically.

## Architecture

The system is composed of two main services, **Dispatcher** and **Executor**, communicating via an internal network and a shared volume.

1.  **Dispatcher**:
    -   **Role**: API Gateway and Coordinator.
    -   **Networking**: Connected to both the external network (to receive API requests and download files) and the internal `sandbox_network`.
    -   **Function**: Receives code execution requests, downloads any specified files to the shared volume, and forwards the execution request to the Executor.

2.  **Executor**:
    -   **Role**: Secure Sandbox.
    -   **Networking**: Isolated on the internal `sandbox_network` with **no internet access**.
    -   **Security**: Runs with `read-only` root filesystem, dropped capabilities (`cap-drop=ALL`), `no-new-privileges`, and strict resource limits (CPU/Memory/PIDs).
    -   **Function**: Executes the Python script in a separate process and returns the output to the Dispatcher.

3.  **Shared Volume**:
    -   Used to pass input files (code and data) from the Dispatcher to the Executor.

**Workflow**:
1.  User sends `POST /run` to Dispatcher.
2.  Dispatcher writes script and data files to the shared volume.
3.  Dispatcher calls Executor to run the script.
4.  Executor runs the script (reading from volume) and returns output.
5.  Dispatcher cleans up and returns response to User.

There is an additional service, a simple Nginx server (named `blob_storage`) that is used to store files to be  downloaded by the Dispatcher for demo purposes.

![architecture](architecture.png)

## Configuration and extension

The Python version and packages available to the executor can be configured by modifying the `executor/Dockerfile` and `executor/requirements.txt` files.

This implementation only supports one executor, but the architecture is designed to support multiple, so such an extension should be straightforward.