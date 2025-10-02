# Architecture Overview

This project implements a port scanner with the following core workflow:

```mermaid
graph TD
    A[Start] --> B{Read targets from ips_formatados.txt};
    B --> C{Parse targets (IPs and Ports)};
    C --> D{Scan targets in parallel};
    D --> E{Collect scan results};
    E --> F{Generate network report};
    F --> G{Save reports to files};
    G --> H[End];

    subgraph Core Functions
        C --> parse_targets;
        D --> check_port;
        D --> scan_targets;
        F --> generate_network_report;
        G --> save_reports;
    end
```

**Key Entry Points:**
- [`port_scan/port_scan.py:112`](port_scan/port_scan.py:112) (`if __name__ == "__main__":` block): Orchestrates the entire scanning process.
- [`port_scan/port_scan.py:11`](port_scan/port_scan.py:11) (`parse_targets`): Reads and processes target IPs and port ranges from a file.
- [`port_scan/port_scan.py:52`](port_scan/port_scan.py:52) (`check_port`): Attempts to establish a connection to a given IP and port.
- [`port_scan/port_scan.py:61`](port_scan/port_scan.py:61) (`scan_targets`): Manages the parallel scanning of targets using a multiprocessing pool.
- [`port_scan/port_scan.py:71`](port_scan/port_scan.py:71) (`generate_network_report`): Aggregates scan results into a network-based report.
- [`port_scan/port_scan.py:90`](port_scan/port_scan.py:90) (`save_reports`): Writes detailed and summarized reports to text files.
