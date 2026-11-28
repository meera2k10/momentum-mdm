LOAD CSV WITH HEADERS FROM 'file:///nodes.csv' AS r
CALL apoc.create.node([r.kind], {id: r.id, label: r.label, text: r.text}) YIELD node RETURN count(node);
LOAD CSV WITH HEADERS FROM 'file:///edges.csv' AS r
MATCH (a {id: r.from}), (b {id: r.to})
CALL apoc.create.relationship(a, r.rel, {}, b) YIELD rel RETURN count(rel);
// Example: facts the AI may see for Elena
// MATCH (c:Customer {label:'Elena Rossi (ER)'})-[:HAS_FACT]->(f:Fact) OPTIONAL MATCH (f)-[:GATED_BY]->(k:Consent) RETURN f.id, k.label;
