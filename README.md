
# FastAPI CPU Load & Resource Dashboard

## Overview

This project implements a containerized FastAPI web application that displays a system dependency and resource usage dashboard. It shows real-time CPU, memory usage, uptime, and hostname information inside a clean frontend, and simulates CPU load with a configurable background burner.

---

## Features

- Real-time dashboard displaying:
  - Installed Python dependencies status
  - CPU usage percentage
  - Memory usage and total memory
  - System uptime (HH:MM:SS format)
  - Container host name
- Background CPU load simulation (~10% CPU by default for 60 seconds)
- API endpoint to stop CPU load simulation early
- Dockerized for easy container deployment

---

## Prerequisites

- Docker installed on your machine
- Basic understanding of running Docker containers

---

## Setup & Usage

1. **Clone the repository:**

git clone <your-repo-url>
cd fastapi-cpu-dashboard



2. **Build the Docker image:**

docker build -t fastapi-cpu-dashboard .



3. **Run the container:**

Run detached and expose port 8000:

docker run -d -p 8000:8000 fastapi-cpu-dashboard



4. **Access the dashboard:**

Open your browser to [http://localhost:8000/](http://localhost:8000/)

5. **Stop CPU burn early (optional):**

To stop the simulated CPU load before it finishes:

curl -X POST http://localhost:8000/stop-cpu-burn



---

## Project Structure

fastapi-cpu-dashboard/

├── Dockerfile

├── requirements.txt

├── main.py

└── templates/

└── index.html



---

## Customization

- Adjust CPU burn load by modifying `target_cpu_pct` parameter in `main.py` `cpu_burn` function.
- Extend dashboard metrics by adding new API endpoints and frontend updates.

---

## Notes

- Without Docker volumes, data inside containers is ephemeral and lost when containers are removed.
- The CPU load simulation increases CPU usage roughly corresponding to the configured percentage (default ~10%).

---

## License

MIT License

---

For issues, questions, or contributions, please open an issue or pull request in this repository.
