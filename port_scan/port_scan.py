import socket
import sys
from collections import defaultdict
from ipaddress import IPv4Network, ip_network
from multiprocessing import Pool
from typing import Dict, List, Tuple

from loguru import logger


def parse_targets(file_path: str) -> List[Tuple[str, int]]:
    targets = []
    with open(file_path, "r") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue

            parts = line.split()
            if len(parts) < 2:
                continue

            ip_or_net, port_str = parts[0], parts[1]

            # Processar portas
            try:
                if "-" in port_str:
                    start, end = map(int, port_str.split("-"))
                    ports = list(range(start, end + 1))
                else:
                    ports = [int(port_str)]
            except ValueError:
                continue

            # Processar IPs/redes
            try:
                network = ip_network(ip_or_net, strict=False)
                if isinstance(network, IPv4Network):
                    if network.prefixlen < 32:
                        for host in network.hosts():
                            for port in ports:
                                targets.append((str(host), port))
                    else:
                        for port in ports:
                            targets.append((str(network.network_address), port))
            except ValueError:
                continue

    return targets


def check_port(target: Tuple[str, int], timeout: float = 3.0) -> Tuple[str, int, bool]:
    ip, port = target
    try:
        with socket.create_connection((ip, port), timeout=timeout):
            return (ip, port, True)
    except (socket.timeout, ConnectionRefusedError):
        return (ip, port, False)


def scan_targets(
    targets: List[Tuple[str, int]], workers: int = 20
) -> Dict[str, Dict[int, bool]]:
    results = defaultdict(dict)
    with Pool(workers) as pool:
        for ip, port, status in pool.imap_unordered(check_port, targets):
            results[ip][port] = status
    return results


def generate_network_report(
    results: Dict[str, Dict[int, bool]],
) -> Dict[str, Dict[int, List[str]]]:
    network_report: Dict[str, Dict[int, List[str]]] = defaultdict(
        lambda: defaultdict(list)
    )

    for ip, ports in results.items():
        # Extrai a rede /24 (primeiros 3 octetos)
        network_prefix = ".".join(ip.split(".")[:3])
        network = f"{network_prefix}.0/24"

        for port, status in ports.items():
            if status:
                network_report[network][port].append(ip)

    return network_report


def save_reports(network_report: Dict[str, Dict[int, List[str]]]):
    # Relatório completo por rede
    with open("relatorio_redes.txt", "w") as f:
        for network in sorted(network_report.keys()):
            f.write(f"\n=== Rede {network} ===\n")
            for port in sorted(network_report[network].keys()):
                ips = network_report[network][port]
                message = f"Porta {port} aberta em {len(ips)} IPs:\n"
                f.write(message)
                for ip in sorted(ips):
                    f.write(f"  - {ip}\n")

    # Relatório resumido
    with open("relatorio_resumido.txt", "w") as f:
        f.write("Resumo por rede:\n")
        for network in sorted(network_report.keys()):
            f.write(f"\nRede {network}:\n")
            for port in sorted(network_report[network].keys()):
                count = len(network_report[network][port])
                f.write(f"  - Porta {port}: {count} IPs acessíveis\n")


if __name__ == "__main__":
    logger.remove()
    logger.add(sys.stderr, level="INFO")

    logger.info("Lendo arquivo de targets...")
    targets = parse_targets("ips_formatados.txt")

    if not targets:
        logger.error("Nenhum target válido encontrado")
        sys.exit(1)

    logger.info(f"Iniciando scan em {len(targets)} alvos...")
    results = scan_targets(targets)

    logger.info("Gerando relatórios...")
    network_report = generate_network_report(results)
    save_reports(network_report)

    logger.success("Relatórios gerados:")
    logger.success("- relatorio_redes.txt (detalhado por IP)")
    logger.success("- relatorio_resumido.txt (contagem por porta)")
