# test_final_connection.py
from neo4j import GraphDatabase
import config

def test_final_connection():
    try:
        driver = GraphDatabase.driver(
            config.Config.NEO4J_URI,
            auth=(config.Config.NEO4J_USERNAME, config.Config.NEO4J_PASSWORD)
        )
        
        with driver.session() as session:
            # Test basic connection
            result = session.run("RETURN 'Neo4j Connection Successful!' as message")
            record = result.single()
            print(f"✓ {record['message']}")
            
            # Clear any existing data
            session.run("MATCH (n) DETACH DELETE n")
            print("✓ Database cleared")
            
            # Test creating a node
            session.run("CREATE (t:Test {name: 'Test Node'})")
            print("✓ Test node created")
            
            # Test querying
            result = session.run("MATCH (t:Test) RETURN t.name as name")
            record = result.single()
            print(f"✓ Test query successful: {record['name']}")
            
            # Clean up
            session.run("MATCH (t:Test) DELETE t")
            print("✓ Test cleanup completed")
        
        driver.close()
        return True
        
    except Exception as e:
        print(f"✗ Connection failed: {e}")
        return False

if __name__ == "__main__":
    success = test_final_connection()
    if success:
        print("\n🎉 Neo4j is ready! You can now run the application.")
    else:
        print("\n❌ There's still an issue with Neo4j connection.")