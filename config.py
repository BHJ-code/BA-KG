"""Neo4j connection — copy to config.py and edit credentials."""
from py2neo import Graph

try:
    graph = Graph("bolt://localhost:7687", auth=("neo4j", "neo4j123"))
    graph.run("RETURN 1 AS test")
except Exception:
    try:
        graph = Graph("http://localhost:7474", auth=("neo4j", "neo4j123"))
        graph.run("RETURN 1 AS test")
    except Exception:
        graph = None
