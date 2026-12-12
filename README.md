![SmartOS Banner](assets/banner.svg)

# SmartOS

### Intelligent Operating System Simulator and Resource Manager

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1.3-000000?style=for-the-badge&logo=flask)
![Windows](https://img.shields.io/badge/Platform-Windows-0078D4?style=for-the-badge)
![Tests](https://img.shields.io/badge/Tests-14%20Passed-22C55E?style=for-the-badge)
![Version](https://img.shields.io/badge/Version-1.0.0-6366F1?style=for-the-badge)

[![SmartOS Automated Tests](https://github.com/abdulbasit240/SmartOS/actions/workflows/tests.yml/badge.svg)](https://github.com/abdulbasit240/SmartOS/actions/workflows/tests.yml)
![Release](https://img.shields.io/github/v/release/abdulbasit240/SmartOS)
![Repository Size](https://img.shields.io/github/repo-size/abdulbasit240/SmartOS)
![Last Commit](https://img.shields.io/github/last-commit/abdulbasit240/SmartOS)

[Latest Release](https://github.com/abdulbasit240/SmartOS/releases/latest) |
[Automated Tests](https://github.com/abdulbasit240/SmartOS/actions) |
[Report an Issue](https://github.com/abdulbasit240/SmartOS/issues)

## Project Overview

SmartOS is an interactive, web-based operating system simulator and resource management application developed using Python and Flask.

The system combines actual Windows resource monitoring with educational simulations of operating system algorithms. It provides a modern dashboard, interactive inputs, performance calculations and practical execution results.

## Application Preview

### Live System Dashboard

![SmartOS Dashboard](screenshots/dashboard.png)

### Process Management

![Process Management](screenshots/process-management.png)

### CPU Scheduling

![CPU Scheduling](screenshots/cpu-scheduling.png)

### Memory Management

![Memory Management](screenshots/memory-management.png)

### Deadlock Detection

![Deadlock Detection](screenshots/deadlock-detection.png)

### Automated Testing

![Automated Testing](screenshots/automated-testing.png)

## Key Features

- Real-time CPU, RAM and disk monitoring
- Live Windows process monitoring
- Actual parent and child process execution
- CPU scheduling with interactive Gantt charts
- Concurrent thread execution
- Interprocess communication using pipes
- Dynamic memory allocation
- Virtual memory and page replacement
- Deadlock safety analysis, detection and prevention
- Producer-consumer synchronization
- Disk scheduling simulation
- Actual file creation, modification and retrieval
- Responsive dark-themed interface
- Automated testing through GitHub Actions

## Operating System Modules

| Module | Implementation |
|---|---|
| System Monitoring | Live CPU, RAM, disk and process information |
| Process Management | Python multiprocessing and process lifecycle |
| CPU Scheduling | FCFS, SJF, SRTF, Priority, Round Robin |
| Thread Management | Python threading |
| IPC | Multiprocessing pipes |
| Memory Management | First Fit, Next Fit, Best Fit, Worst Fit |
| Page Replacement | FIFO, LRU, Optimal, LFU |
| Deadlock Management | Banker's safety algorithm, detection and prevention |
| Synchronization | Locks, semaphores and Producer-Consumer |
| Disk Scheduling | FCFS, SSTF, SCAN, C-SCAN |
| File Management | File creation, reading, appending and directory operations |

## System Architecture

```mermaid
flowchart TD
    A[SmartOS Web Interface] --> B[Flask Application]
    B --> C[OS Laboratory Engine]
    B --> D[Windows Resource Monitor]
    C --> E[Scheduling Algorithms]
    C --> F[Memory and Paging]
    C --> G[Deadlock Management]
    C --> H[Threads and IPC]
    C --> I[Synchronization]
    C --> J[Disk Scheduling]
    C --> K[File Management]
    C --> P[Process Management]
    D --> L[Windows System Resources]
    K --> M[Local File Storage]
    P --> L
    H --> L
    I --> L
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend and OS algorithms |
| Flask | Web application framework |
| HTML5 | Frontend structure |
| CSS3 | Responsive interface design |
| JavaScript | Interactive functionality |
| SVG | Performance visualization |
| Psutil | System resource monitoring |
| Multiprocessing | Process execution and communication |
| Threading | Concurrency and synchronization |
| Pathlib | File management |
| Unittest | Automated software testing |
| Git | Version control |
| GitHub Actions | Continuous Integration |

## Project Structure

```text
SmartOS/
├── .github/
│   └── workflows/
│       └── tests.yml
├── assets/
│   ├── logo.svg
│   └── banner.svg
├── modules/
│   ├── __init__.py
│   ├── cpu_scheduler.py
│   ├── deadlock_manager.py
│   ├── disk_scheduler.py
│   ├── file_manager.py
│   ├── ipc_manager.py
│   ├── lab_engine.py
│   ├── lab_routes.py
│   ├── memory_manager.py
│   ├── page_replacement.py
│   ├── process_manager.py
│   ├── synchronization.py
│   ├── system_monitor.py
│   └── thread_manager.py
├── screenshots/
├── static/
│   ├── css/
│   │   ├── style.css
│   │   └── os_modules.css
│   └── js/
│       ├── script.js
│       ├── lab.js
│       └── os_modules.js
├── templates/
│   ├── index.html
│   ├── lab.html
│   ├── navigation.html
│   └── os_modules.html
├── tests/
│   └── test_algorithms.py
├── app.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation and Setup

### Prerequisites

- Windows 10 or Windows 11
- Python 3.12
- Git
- Web browser

### Clone the Repository

```powershell
git clone https://github.com/abdulbasit240/SmartOS.git
cd SmartOS
```

### Create Virtual Environment

```powershell
python -m venv .venv
```

### Activate Virtual Environment

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

### Install Dependencies

```powershell
python -m pip install -r requirements.txt
```

### Run SmartOS

```powershell
python app.py
```

Open the application in your browser:

http://127.0.0.1:5000

## Automated Testing

Run the complete automated test suite:

```powershell
python -m unittest discover -s tests -p "test_algorithms.py" -v
```

### Verified Local Test Results

| Metric | Result |
|---|---|
| Total Tests | 14 |
| Passed | 14 |
| Failed | 0 |
| Test Success Rate | 100% |
| Recorded Execution Time | 2.288 seconds |

All 14 defined automated tests passed successfully on Windows.

### Test Coverage

| Test | Verified Result |
|---|---|
| Process Management | Passed |
| CPU Scheduling | Passed |
| Thread Management | Passed |
| Interprocess Communication | Passed |
| Memory Management | Passed |
| Page Replacement | Passed |
| Deadlock Safety | Passed |
| Deadlock Detection | Passed |
| Deadlock Prevention | Passed |
| Synchronization | Passed |
| Disk Scheduling | Passed |
| File Management | Passed |
| Frontend Routes | Passed |
| API Integration | Passed |

## Continuous Integration

SmartOS uses GitHub Actions to automatically validate the application whenever changes are pushed to the main branch or submitted through pull requests targeting main.

The workflow runs in a Windows environment using Python 3.12.

### CI Workflow

```mermaid
flowchart LR
    A[Code Push or Pull Request] --> B[GitHub Actions]
    B --> C[Windows Runner]
    C --> D[Setup Python]
    D --> E[Install Dependencies]
    E --> F[Execute Automated Tests]
    F --> G{Tests Passed?}
    G -->|Yes| H[Successful Build]
    G -->|No| I[Failed Build]
```

### Initial CI Execution

| Parameter | Result |
|---|---|
| Workflow | SmartOS Automated Tests |
| Runner | Windows |
| Branch | main |
| Workflow Status | Passed |
| Recorded Execution Time | 25 seconds |

[View GitHub Actions Results](https://github.com/abdulbasit240/SmartOS/actions)

## Actual Execution vs Simulation

SmartOS performs actual resource monitoring, process creation, thread execution, pipe communication, synchronization and file operations.

CPU scheduling, memory allocation, page replacement, deadlock analysis and disk scheduling are educational simulations.

The application does not modify the Windows kernel or its scheduling policies.

## Project Objectives

- Demonstrate fundamental operating system concepts.
- Improve understanding through interactive simulations.
- Monitor actual Windows system resources.
- Provide practical implementation evidence.
- Compare operating system algorithms.
- Validate functionality through automated testing.

## Project Limitations

- Designed primarily for local Windows execution.
- Scheduling and memory algorithms operate in a simulated environment.
- File operations are designed to remain within the SmartOS storage directory.
- The application is intended for educational use and local demonstration.
- Public server deployment requires additional security controls.

## Future Enhancements

- Automated algorithm recommendations
- Advanced memory visualization
- Exportable performance reports
- Additional scheduling algorithms
- Cross-platform compatibility
- Interactive algorithm comparison dashboard

## Project Release

| Information | Details |
|---|---|
| Version | v1.0.0 |
| Release Type | Initial Release |
| Platform | Windows |
| Development Status | Completed |
| Local Automated Tests | 14/14 Passed |
| Continuous Integration | Configured |

[Download SmartOS v1.0.0](https://github.com/abdulbasit240/SmartOS/releases/tag/v1.0.0)

## Developer

<img src="assets/logo.svg" width="80" alt="SmartOS Logo">

**Abdul Basit**

The University of Lahore

Operating Systems | Fall 2026

GitHub: [abdulbasit240](https://github.com/abdulbasit240)

---

<p align="center">
  <b>SmartOS v1.0.0</b><br>
  Operating System Simulation and Resource Management
</p>
