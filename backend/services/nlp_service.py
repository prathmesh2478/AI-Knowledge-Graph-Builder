import spacy
import re
from typing import List, Dict, Tuple

class NLPService:
    def __init__(self):
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            print("Downloading spaCy model...")
            from spacy.cli import download
            download("en_core_web_sm")
            self.nlp = spacy.load("en_core_web_sm")
    
    def extract_entities(self, text: str) -> List[Dict]:
        """Extract entities from text using spaCy"""
        doc = self.nlp(text)
        entities = []
        
        for ent in doc.ents:
            entities.append({
                'text': ent.text,
                'label': ent.label_,
                'start': ent.start_char,
                'end': ent.end_char
            })
        
        return entities
    
    def extract_relationships(self, text: str, entities: List[Dict]) -> List[Dict]:
        """Extract relationships between entities using dependency parsing"""
        doc = self.nlp(text)
        relationships = []
        
        # Simple relationship extraction based on dependency parsing
        for sent in doc.sents:
            sent_entities = [e for e in entities if e['start'] >= sent.start_char and e['end'] <= sent.end_char]
            
            for i, ent1 in enumerate(sent_entities):
                for j, ent2 in enumerate(sent_entities[i+1:], i+1):
                    # Check if entities are connected by a verb or preposition
                    if self.are_entities_related(ent1, ent2, sent.text):
                        relationships.append({
                            'source': ent1['text'],
                            'target': ent2['text'],
                            'type': 'related_to',
                            'sentence': sent.text
                        })
        
        return relationships
    
    def are_entities_related(self, ent1: Dict, ent2: Dict, sentence: str) -> bool:
        """Check if two entities are related in a sentence"""
        # Simple implementation - can be enhanced with more sophisticated NLP
        sent_doc = self.nlp(sentence)
        
        # Look for verbs or prepositions between entities
        ent1_pos = sentence.find(ent1['text'])
        ent2_pos = sentence.find(ent2['text'])
        
        if ent1_pos == -1 or ent2_pos == -1:
            return False
        
        start = min(ent1_pos, ent2_pos) + len(ent1['text'] if ent1_pos < ent2_pos else ent2['text'])
        end = max(ent1_pos, ent2_pos)
        
        between_text = sentence[start:end].strip()
        between_doc = self.nlp(between_text)
        
        # Check for verbs or prepositions
        has_verb = any(token.pos_ == 'VERB' for token in between_doc)
        has_prep = any(token.pos_ == 'ADP' for token in between_doc)
        
        return has_verb or has_prep