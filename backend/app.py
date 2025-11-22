from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from werkzeug.utils import secure_filename
import config
from services.document_processor import DocumentProcessor
from services.nlp_service import NLPService
from services.neo4j_service import Neo4jService

app = Flask(__name__)
CORS(app)
app.config.from_object(config.Config)

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize services
nlp_service = NLPService()
db_service = Neo4jService()

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in {'pdf', 'txt', 'docx'}

@app.route('/api/upload', methods=['POST'])
def upload_document():
    """Handle document upload and processing"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        try:
            # Process document
            text, file_type = DocumentProcessor.process_document(file_path)
            
            # Extract entities and relationships
            entities = nlp_service.extract_entities(text)
            relationships = nlp_service.extract_relationships(text, entities)
            
            # Clear existing data and populate Neo4j
            db_service.clear_database()
            
            for entity in entities:
                db_service.create_entity(entity)
            
            for relationship in relationships:
                db_service.create_relationship(relationship)
            
            # Get graph data for response
            graph_data = db_service.get_graph_data()
            
            return jsonify({
                'message': 'Document processed successfully',
                'entities_count': len(entities),
                'relationships_count': len(relationships),
                'graph_data': graph_data,
                'text_preview': text[:500] + '...' if len(text) > 500 else text
            })
            
        except Exception as e:
            return jsonify({'error': f'Processing failed: {str(e)}'}), 500
        finally:
            # Clean up uploaded file
            if os.path.exists(file_path):
                os.remove(file_path)
    
    return jsonify({'error': 'Invalid file type'}), 400

@app.route('/api/graph', methods=['GET'])
def get_graph_data():
    """Get current graph data"""
    try:
        graph_data = db_service.get_graph_data()
        return jsonify(graph_data)
    except Exception as e:
        return jsonify({'error': f'Failed to get graph data: {str(e)}'}), 500

@app.route('/api/clear', methods=['POST'])
def clear_graph():
    """Clear all graph data"""
    try:
        db_service.clear_database()
        return jsonify({'message': 'Graph cleared successfully'})
    except Exception as e:
        return jsonify({'error': f'Failed to clear graph: {str(e)}'}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy'})


if __name__ == '__main__':
    print("🚀 Starting AI Knowledge Graph Builder with Neo4j...")
    app.run(debug=True, port=5000)