"""NetworkX statistical association graph builder (never claims causality)."""

from typing import List, Dict, Any
import networkx as nx


def build_association_graph(
    signals: List[Dict[str, Any]],
    news: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Construct a bipartite/multi-type association graph of countries, indicators, and news topics."""
    G = nx.Graph()

    for sig in signals:
        c_id = f"country:{sig.get('country_iso3', 'UNK')}"
        i_id = f"indicator:{sig.get('indicator_code', 'UNK')}"
        G.add_node(c_id, label=sig.get("country_name", c_id), type="country")
        G.add_node(i_id, label=sig.get("indicator_name", i_id), type="indicator")
        weight = float(sig.get("risk_score", 0)) / 100.0
        if G.has_edge(c_id, i_id):
            G[c_id][i_id]["weight"] = max(G[c_id][i_id]["weight"], round(weight, 3))
        else:
            G.add_edge(c_id, i_id, weight=round(weight, 3), relationship="statistical_signal")

    for art in news:
        c_iso = art.get("country_iso3")
        topic = art.get("topic", "macroeconomics")
        t_id = f"topic:{topic}"
        G.add_node(t_id, label=topic.replace("_", " ").title(), type="topic")
        if c_iso:
            c_id = f"country:{c_iso}"
            if not G.has_node(c_id):
                G.add_node(c_id, label=c_iso, type="country")
            if G.has_edge(c_id, t_id):
                G[c_id][t_id]["weight"] = round(G[c_id][t_id]["weight"] + 0.1, 3)
            else:
                G.add_edge(c_id, t_id, weight=0.2, relationship="news_cooccurrence")

    nodes = [
        {"id": n, **data, "degree": G.degree(n)}
        for n, data in G.nodes(data=True)
    ]
    edges = [
        {"source": u, "target": v, **data}
        for u, v, data in G.edges(data=True)
    ]
    return {
        "nodes": nodes,
        "edges": edges,
        "disclaimer": "Edges represent statistical associations and co-occurrences only, not causal relationships.",
    }
