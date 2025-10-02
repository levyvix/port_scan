import socket
from io import StringIO
from unittest.mock import Mock

from port_scan.port_scan import (check_port, generate_network_report,
                                 parse_targets, save_reports, scan_targets)


def test_parse_targets(monkeypatch):
    content = "192.168.1.1 80\n192.168.1.2 443-445\n"
    monkeypatch.setattr("builtins.open", lambda f, mode: StringIO(content))
    targets = parse_targets("dummy")
    expected = [
        ("192.168.1.1", 80),
        ("192.168.1.2", 443),
        ("192.168.1.2", 444),
        ("192.168.1.2", 445),
    ]
    assert targets == expected


def test_test_port_open(monkeypatch):
    mock_socket = Mock()
    mock_socket.__enter__ = Mock(return_value=mock_socket)
    mock_socket.__exit__ = Mock(return_value=None)
    monkeypatch.setattr("socket.create_connection", Mock(return_value=mock_socket))
    result = check_port(("127.0.0.1", 80))
    assert result == ("127.0.0.1", 80, True)


def test_test_port_closed(monkeypatch):
    monkeypatch.setattr(
        "socket.create_connection", Mock(side_effect=ConnectionRefusedError)
    )
    result = check_port(("127.0.0.1", 80))
    assert result == ("127.0.0.1", 80, False)


def test_test_port_timeout(monkeypatch):
    monkeypatch.setattr("socket.create_connection", Mock(side_effect=socket.timeout))
    result = check_port(("127.0.0.1", 80))
    assert result == ("127.0.0.1", 80, False)


def test_scan_targets(monkeypatch):
    class MockPool:
        def __init__(self, workers):
            pass

        def imap_unordered(self, func, iterable):
            for item in iterable:
                yield func(item)

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

    def mock_check_port(target):
        ip, port = target
        if port == 80:
            return (ip, port, True)
        else:
            return (ip, port, False)

    monkeypatch.setattr("port_scan.port_scan.Pool", MockPool)
    monkeypatch.setattr("port_scan.port_scan.check_port", mock_check_port)
    targets = [("192.168.1.1", 80), ("192.168.1.1", 443), ("192.168.1.2", 80)]
    results = scan_targets(targets, workers=1)
    expected = {"192.168.1.1": {80: True, 443: False}, "192.168.1.2": {80: True}}
    assert results == expected


def test_generate_network_report():
    results = {
        "192.168.1.1": {80: True, 443: False},
        "192.168.1.2": {80: True},
        "192.168.2.1": {22: True},
    }
    network_report = generate_network_report(results)
    expected = {
        "192.168.1.0/24": {80: ["192.168.1.1", "192.168.1.2"]},
        "192.168.2.0/24": {22: ["192.168.2.1"]},
    }
    assert network_report == expected


def test_save_reports(monkeypatch):
    class MockFile:
        def __init__(self):
            self.content = ""

        def write(self, s):
            self.content += s

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

    files = {}

    def mock_open(filename, mode):
        if filename not in files:
            files[filename] = MockFile()
        return files[filename]

    monkeypatch.setattr("builtins.open", mock_open)

    network_report = {
        "192.168.1.0/24": {80: ["192.168.1.1", "192.168.1.2"]},
        "192.168.2.0/24": {22: ["192.168.2.1"]},
    }
    save_reports(network_report)

    expected_redes = (
        "\n=== Rede 192.168.1.0/24 ===\n"
        "Porta 80 aberta em 2 IPs:\n"
        "  - 192.168.1.1\n"
        "  - 192.168.1.2\n"
        "\n=== Rede 192.168.2.0/24 ===\n"
        "Porta 22 aberta em 1 IPs:\n"
        "  - 192.168.2.1\n"
    )
    expected_resumido = (
        "Resumo por rede:\n"
        "\nRede 192.168.1.0/24:\n"
        "  - Porta 80: 2 IPs acessíveis\n"
        "\nRede 192.168.2.0/24:\n"
        "  - Porta 22: 1 IPs acessíveis\n"
    )

    assert files["relatorio_redes.txt"].content == expected_redes
    assert files["relatorio_resumido.txt"].content == expected_resumido
