"""Tests for the resolved decision parameters in config/project.yaml."""

from pathlib import Path

import pytest
import yaml

CONFIG_PATH = Path(__file__).resolve().parents[1] / "config" / "project.yaml"


@pytest.fixture(scope="module")
def config():
    with CONFIG_PATH.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def test_default_scoring_weights(config):
    """S = -(w_c * C + w_d * D) uses SRS defaults (Project Reference 4, Phase I 5.3)."""
    assert config["w_c"] == 10
    assert config["w_d"] == 3
    assert config["w_c"] > config["w_d"]


def test_latency_budgets(config):
    """Phase I report Table 4.2 and SRS section 4.3 targets."""
    assert config["provisional_latency_s"] == 1
    assert config["twin_test_latency_s"] == 5
    assert config["end_to_end_latency_s"] == 8
    assert config["dashboard_refresh_s"] == 2
    assert config["provisional_latency_s"] < config["twin_test_latency_s"] < config["end_to_end_latency_s"]


def test_twin_fidelity_and_topology(config):
    """SDD section 6 / Phase I Table 7.1 RMSE < 2%; 8-15 node topology."""
    assert config["rmse_threshold"] == 0.02
    assert config["topology_node_min"] == 8
    assert config["topology_node_max"] == 15
    assert config["topology_node_min"] <= config["topology_node_max"]


def test_demo_attack_set(config):
    """M3 acceptance criteria and Project Reference 5.4 MUST attacks."""
    assert config["demo_attacks"] == ["syn_flood", "ssh_brute_force", "port_scan"]
    assert config["target_scope"] == "topology_subnet_only"


def test_resolved_implementation_choices(config):
    """Section 11 decisions settled in resolve-open-decisions specs."""
    assert config["classifier"] == "random_forest"
    assert config["feature_extraction"] == "scapy_dpkt_tcpdump"
    assert config["twin_form"] == "second_mininet_instance"
    assert config["sdn_control"] == "ovs_ofctl"
    assert config["dashboard_transport"] == "polling"
    assert config["provisional_action"] == "rate_limit"
    assert config["candidates"] == ["isolate_node", "block_source_ip", "rate_limit"]
