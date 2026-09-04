"""World model tests for NetSentinel AI.

Covers the ``services.world_model`` package: LSTM / Transformer /
GNN forward passes, ``StateVectorBuilder`` 32-dim construction and
K-step forward simulation. Uses CPU tensors only; the GNN test skips
when ``torch_geometric`` is unavailable.
"""

import pytest
import torch


def test_lstm_forward_shape():
    """LSTM maps (1, 10, 32) -> (1, 32)."""
    from services.world_model.lstm_model import LSTMDynamicsModel

    model = LSTMDynamicsModel(state_dim=32)
    model.eval()
    with torch.no_grad():
        out = model(torch.randn(1, 10, 32))
    assert out.shape == (1, 32)


def test_lstm_rejects_bad_input():
    """LSTM raises on non-3D input or wrong state dim."""
    from services.world_model.lstm_model import LSTMDynamicsModel

    model = LSTMDynamicsModel(state_dim=32)
    with pytest.raises(ValueError):
        model(torch.randn(10, 32))
    with pytest.raises(ValueError):
        model(torch.randn(1, 10, 16))


@pytest.mark.slow
def test_transformer_forward_shape():
    """Temporal Transformer maps (batch, seq, 32) -> (batch, 32)."""
    from services.world_model.transformer_model import TemporalTransformerModel

    model = TemporalTransformerModel(
        state_dim=32, d_model=32, nhead=4, num_layers=1
    )
    model.eval()
    with torch.no_grad():
        out = model(torch.randn(2, 10, 32))
    assert out.shape == (2, 32)


@pytest.mark.slow
def test_gnn_forward_shape(sample_flows_df):
    """GNN forward over a built host-flow graph keeps node_dim=32."""
    pytest.importorskip("torch_geometric")
    from services.world_model.gnn_model import GNNDynamicsModel

    model = GNNDynamicsModel(node_dim=32)
    model.eval()
    # sample_flows_df is flow-only; merged frames also carry these
    # packet-level columns, which build_graph reads for node features.
    flows = sample_flows_df.head(10).copy()
    for col, default in (
        ("mean_ttl", 64.0),
        ("port_scan_score", 0.0),
        ("payload_entropy", 0.0),
    ):
        if col not in flows.columns:
            flows[col] = default
    data = model.build_graph(flows)
    with torch.no_grad():
        out = model(data)
    assert out.shape[1] == 32
    assert out.shape[0] == data.num_nodes


def test_gnn_rejects_empty_frame():
    """build_graph raises on an empty DataFrame."""
    pytest.importorskip("torch_geometric")
    import pandas as pd

    from services.world_model.gnn_model import GNNDynamicsModel

    with pytest.raises(ValueError):
        GNNDynamicsModel(node_dim=32).build_graph(pd.DataFrame())


def test_state_builder_shape(sample_flows_df):
    """StateVectorBuilder builds an (n, 32) state DataFrame."""
    from services.world_model.state_representation import StateVectorBuilder

    builder = StateVectorBuilder()
    states = builder.build(sample_flows_df)
    assert states.shape == (len(sample_flows_df), 32)
    assert list(states.columns) == [f"state_{i}" for i in range(32)]


def test_state_builder_empty():
    """StateVectorBuilder returns empty output for empty input."""
    import pandas as pd

    from services.world_model.state_representation import StateVectorBuilder

    assert StateVectorBuilder().build(pd.DataFrame()).empty


@pytest.mark.slow
def test_forward_simulation_k5():
    """LSTM forward_simulation rolls out K=5 future states."""
    from services.world_model.lstm_model import LSTMDynamicsModel

    model = LSTMDynamicsModel(state_dim=32)
    seq = torch.randn(1, 10, 32)
    with torch.no_grad():
        rollout = model.forward_simulation(seq, K=5)
    assert rollout.shape == (1, 5, 32)
