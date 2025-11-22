from neo4j import GraphDatabase
from typing import Dict, List
import config

class Neo4jService:
    def __init__(self):
        self.driver = GraphDatabase.driver(
            config.Config.NEO4J_URI,
            auth=(config.Config.NEO4J_USERNAME, config.Config.NEO4J_PASSWORD)
        )
        print("✓ Neo4j service initialized with provided credentials")
    
    def close(self):
        self.driver.close()
    
    def clear_database(self):
        """Clear all nodes and relationships"""
        with self.driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")
    
    def create_entity(self, entity: Dict):
        """Create an entity node"""
        with self.driver.session() as session:
            session.run(
                "MERGE (e:Entity {name: $name, type: $type})",
                name=entity['text'],
                type=entity['label']
            )
    
    def create_relationship(self, relationship: Dict):
        """Create a relationship between entities"""
        with self.driver.session() as session:
            session.run(
                """MATCH (a:Entity {name: $source}), (b:Entity {name: $target})
                MERGE (a)-[r:RELATED_TO {type: $type}]->(b)
                SET r.sentence = $sentence""",
                source=relationship['source'],
                target=relationship['target'],
                type=relationship['type'],
                sentence=relationship['sentence']
            )
    
    def get_all_entities(self) -> List[Dict]:
        """Get all entities from the database"""
        with self.driver.session() as session:
            result = session.run("MATCH (e:Entity) RETURN e.name as name, e.type as type")
            return [{"name": record["name"], "type": record["type"]} for record in result]
    
    def get_all_relationships(self) -> List[Dict]:
        """Get all relationships from the database"""
        with self.driver.session() as session:
            result = session.run("""
                MATCH (a:Entity)-[r:RELATED_TO]->(b:Entity)
                RETURN a.name as source, b.name as target, r.type as type, r.sentence as sentence
            """)
            return [
                {
                    "source": record["source"],
                    "target": record["target"],
                    "type": record["type"],
                    "sentence": record["sentence"]
                }
                for record in result
            ]
    
    def get_graph_data(self) -> Dict:
        """Get complete graph data for visualization"""
        with self.driver.session() as session:
            # Get nodes
            nodes_result = session.run("""
                MATCH (e:Entity)
                RETURN e.name as id, e.type as group, e.name as label
            """)
            nodes = [dict(record) for record in nodes_result]
            
            # Get links
            links_result = session.run("""
                MATCH (a:Entity)-[r:RELATED_TO]->(b:Entity)
                RETURN a.name as source, b.name as target, r.type as type, r.sentence as sentence
            """)
            links = [dict(record) for record in links_result]
            
            return {"nodes": nodes, "links": links}