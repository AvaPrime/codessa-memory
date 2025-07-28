# RAG PIPELINE IMPLEMENTATION GUIDE
## Chat Archive Intelligence Extraction System

### IMPLEMENTATION OVERVIEW

This guide provides step-by-step implementation instructions for the Retrieval Augmented Generation (RAG) pipeline designed to extract intelligence from chat archives and make it accessible to agentic systems.

---

## PHASE 1: ENVIRONMENT SETUP

### Prerequisites Installation

#### Python Environment
```bash
# Create virtual environment
python -m venv rag_pipeline_env
source rag_pipeline_env/bin/activate  # Linux/Mac
# rag_pipeline_env\Scripts\activate   # Windows

# Install core dependencies
pip install -r requirements.txt
```

#### Requirements.txt
```txt
# Core ML/NLP
torch>=2.0.0
transformers>=4.30.0
sentence-transformers>=2.2.2
spacy>=3.6.0
langchain>=0.0.200

# Vector Database
chromadb>=0.4.0
pinecone-client>=2.2.2
weaviate-client>=3.20.0

# Data Processing
pandas>=2.0.0
numpy>=1.24.0
scikit-learn>=1.3.0

# Chat Format Parsing
python-magic>=0.4.27
beautifulsoup4>=4.12.0
lxml>=4.9.0

# API and Storage
fastapi>=0.100.0
uvicorn>=0.22.0
sqlalchemy>=2.0.0
alembic>=1.11.0
redis>=4.6.0

# Monitoring and Logging
prometheus-client>=0.17.0
structlog>=23.1.0
```

#### Docker Setup

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download spaCy model
RUN python -m spacy download en_core_web_sm

COPY ../.. .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## PHASE 2: DATA INGESTION IMPLEMENTATION

### Chat Archive Parser

#### Base Parser Class
```python
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from datetime import datetime
import json
import re

@dataclass
class ChatMessage:
    """Standardized chat message structure"""
    id: str
    timestamp: datetime
    sender: str
    content: str
    message_type: str  # 'user', 'assistant', 'system'
    metadata: Dict[str, Any]
    thread_id: Optional[str] = None
    parent_id: Optional[str] = None

@dataclass
class ChatConversation:
    """Complete conversation structure"""
    conversation_id: str
    title: str
    created_at: datetime
    updated_at: datetime
    messages: List[ChatMessage]
    metadata: Dict[str, Any]
    platform: str  # 'chatgpt', 'gemini', 'claude'

class BaseChatParser(ABC):
    """Base class for chat archive parsers"""
    
    @abstractmethod
    def parse_file(self, file_path: str) -> List[ChatConversation]:
        """Parse chat archive file into standardized format"""
        pass
    
    @abstractmethod
    def validate_format(self, file_path: str) -> bool:
        """Validate if file matches expected format"""
        pass
```

#### ChatGPT Parser Implementation
```python
class ChatGPTParser(BaseChatParser):
    """Parser for ChatGPT export files"""
    
    def parse_file(self, file_path: str) -> List[ChatConversation]:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        conversations = []
        for conv_data in data:
            conversation = self._parse_conversation(conv_data)
            if conversation:
                conversations.append(conversation)
        
        return conversations
    
    def _parse_conversation(self, conv_data: Dict) -> Optional[ChatConversation]:
        try:
            messages = []
            mapping = conv_data.get('mapping', {})
            
            # Build message tree
            for node_id, node_data in mapping.items():
                if node_data.get('message'):
                    message = self._parse_message(node_data, node_id)
                    if message:
                        messages.append(message)
            
            # Sort messages by timestamp
            messages.sort(key=lambda x: x.timestamp)
            
            return ChatConversation(
                conversation_id=conv_data.get('id', ''),
                title=conv_data.get('title', 'Untitled'),
                created_at=datetime.fromtimestamp(conv_data.get('create_time', 0)),
                updated_at=datetime.fromtimestamp(conv_data.get('update_time', 0)),
                messages=messages,
                metadata={'model': conv_data.get('model', 'unknown')},
                platform='chatgpt'
            )
        except Exception as e:
            print(f"Error parsing conversation: {e}")
            return None
    
    def _parse_message(self, node_data: Dict, node_id: str) -> Optional[ChatMessage]:
        message_data = node_data.get('message', {})
        if not message_data:
            return None
        
        content_parts = message_data.get('content', {}).get('parts', [])
        content = ' '.join(str(part) for part in content_parts if part)
        
        if not content.strip():
            return None
        
        return ChatMessage(
            id=node_id,
            timestamp=datetime.fromtimestamp(message_data.get('create_time', 0)),
            sender=message_data.get('author', {}).get('role', 'unknown'),
            content=content,
            message_type=self._determine_message_type(message_data),
            metadata={
                'model': message_data.get('metadata', {}).get('model_slug', ''),
                'finish_reason': message_data.get('metadata', {}).get('finish_details', {}).get('type', '')
            },
            parent_id=node_data.get('parent')
        )
    
    def _determine_message_type(self, message_data: Dict) -> str:
        role = message_data.get('author', {}).get('role', '')
        if role == 'user':
            return 'user'
        elif role == 'assistant':
            return 'assistant'
        else:
            return 'system'
    
    def validate_format(self, file_path: str) -> bool:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return isinstance(data, list) and len(data) > 0
        except:
            return False
```

#### Gemini Parser Implementation
```python
class GeminiParser(BaseChatParser):
    """Parser for Google Gemini export files"""
    
    def parse_file(self, file_path: str) -> List[ChatConversation]:
        # Implementation specific to Gemini export format
        # This would need to be adapted based on actual Gemini export structure
        conversations = []
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Parse Gemini-specific format
        for conv_data in data.get('conversations', []):
            conversation = self._parse_gemini_conversation(conv_data)
            if conversation:
                conversations.append(conversation)
        
        return conversations
    
    def validate_format(self, file_path: str) -> bool:
        # Implement Gemini-specific validation
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return 'conversations' in data
        except:
            return False
```

### File Processor
```python
class ChatArchiveProcessor:
    """Main processor for chat archive files"""
    
    def __init__(self):
        self.parsers = {
            'chatgpt': ChatGPTParser(),
            'gemini': GeminiParser(),
            # Add more parsers as needed
        }
    
    def process_file(self, file_path: str, platform: str = None) -> List[ChatConversation]:
        """Process a chat archive file"""
        if platform:
            if platform not in self.parsers:
                raise ValueError(f"Unsupported platform: {platform}")
            parser = self.parsers[platform]
        else:
            parser = self._detect_format(file_path)
        
        if not parser.validate_format(file_path):
            raise ValueError("Invalid file format")
        
        return parser.parse_file(file_path)
    
    def _detect_format(self, file_path: str) -> BaseChatParser:
        """Auto-detect chat archive format"""
        for platform, parser in self.parsers.items():
            if parser.validate_format(file_path):
                return parser
        
        raise ValueError("Unable to detect chat archive format")
    
    def process_directory(self, directory_path: str) -> List[ChatConversation]:
        """Process all chat files in a directory"""
        import os
        all_conversations = []
        
        for filename in os.listdir(directory_path):
            if filename.endswith('.json'):
                file_path = os.path.join(directory_path, filename)
                try:
                    conversations = self.process_file(file_path)
                    all_conversations.extend(conversations)
                except Exception as e:
                    print(f"Error processing {filename}: {e}")
        
        return all_conversations
```

---

## PHASE 3: INTELLIGENCE EXTRACTION

### Content Analysis Engine
```python
import spacy
from sentence_transformers import SentenceTransformer
from typing import List, Tuple, Dict
import numpy as np
from sklearn.cluster import DBSCAN
from sklearn.feature_extraction.text import TfidfVectorizer

class IntelligenceExtractor:
    """Extract intelligence patterns from chat conversations"""
    
    def __init__(self):
        self.nlp = spacy.load("en_core_web_sm")
        self.sentence_model = SentenceTransformer('all-MiniLM-L6-v2')
        self.tfidf = TfidfVectorizer(max_features=1000, stop_words='english')
    
    def extract_intelligence(self, conversations: List[ChatConversation]) -> Dict[str, Any]:
        """Main intelligence extraction pipeline"""
        
        # Combine all messages for analysis
        all_messages = []
        for conv in conversations:
            all_messages.extend(conv.messages)
        
        intelligence = {
            'concepts': self._extract_concepts(all_messages),
            'patterns': self._identify_patterns(all_messages),
            'entities': self._extract_entities(all_messages),
            'topics': self._cluster_topics(all_messages),
            'relationships': self._map_relationships(all_messages),
            'temporal_trends': self._analyze_temporal_patterns(conversations),
            'incomplete_ideas': self._identify_incomplete_ideas(conversations),
            'decision_points': self._extract_decision_points(all_messages)
        }
        
        return intelligence
    
    def _extract_concepts(self, messages: List[ChatMessage]) -> List[Dict[str, Any]]:
        """Extract key concepts and ideas"""
        concepts = []
        
        for message in messages:
            doc = self.nlp(message.content)
            
            # Extract noun phrases as potential concepts
            for chunk in doc.noun_chunks:
                if len(chunk.text.split()) > 1 and len(chunk.text) > 5:
                    concept = {
                        'text': chunk.text.lower(),
                        'context': message.content,
                        'timestamp': message.timestamp,
                        'sender': message.sender,
                        'confidence': self._calculate_concept_confidence(chunk)
                    }
                    concepts.append(concept)
        
        # Deduplicate and rank concepts
        return self._rank_concepts(concepts)
    
    def _identify_patterns(self, messages: List[ChatMessage]) -> List[Dict[str, Any]]:
        """Identify recurring patterns in conversations"""
        patterns = []
        
        # Extract common question patterns
        question_patterns = []
        for message in messages:
            if message.message_type == 'user' and '?' in message.content:
                question_patterns.append(message.content)
        
        # Extract common response patterns
        response_patterns = []
        for message in messages:
            if message.message_type == 'assistant':
                # Look for common response structures
                sentences = message.content.split('.')
                for sentence in sentences[:3]:  # First few sentences
                    if len(sentence.strip()) > 20:
                        response_patterns.append(sentence.strip())
        
        return {
            'questions': self._find_common_patterns(question_patterns),
            'responses': self._find_common_patterns(response_patterns)
        }
    
    def _extract_entities(self, messages: List[ChatMessage]) -> Dict[str, List[str]]:
        """Extract named entities from conversations"""
        entities = {
            'PERSON': set(),
            'ORG': set(),
            'GPE': set(),  # Geopolitical entities
            'PRODUCT': set(),
            'TECH': set(),
            'CONCEPT': set()
        }
        
        for message in messages:
            doc = self.nlp(message.content)
            for ent in doc.ents:
                if ent.label_ in entities:
                    entities[ent.label_].add(ent.text)
                elif ent.label_ in ['PERSON', 'ORG', 'GPE']:
                    entities[ent.label_].add(ent.text)
        
        # Convert sets to lists and filter
        return {k: list(v) for k, v in entities.items() if v}
    
    def _cluster_topics(self, messages: List[ChatMessage]) -> List[Dict[str, Any]]:
        """Cluster messages into topics using embeddings"""
        if not messages:
            return []
        
        # Create embeddings for all messages
        texts = [msg.content for msg in messages]
        embeddings = self.sentence_model.encode(texts)
        
        # Cluster using DBSCAN
        clustering = DBSCAN(eps=0.3, min_samples=3, metric='cosine')
        cluster_labels = clustering.fit_predict(embeddings)
        
        # Organize topics
        topics = {}
        for i, label in enumerate(cluster_labels):
            if label != -1:  # Ignore noise points
                if label not in topics:
                    topics[label] = []
                topics[label].append(messages[i])
        
        # Generate topic summaries
        topic_summaries = []
        for topic_id, topic_messages in topics.items():
            summary = self._generate_topic_summary(topic_messages)
            topic_summaries.append({
                'id': topic_id,
                'message_count': len(topic_messages),
                'summary': summary,
                'representative_messages': topic_messages[:3],
                'keywords': self._extract_topic_keywords(topic_messages)
            })
        
        return topic_summaries
    
    def _identify_incomplete_ideas(self, conversations: List[ChatConversation]) -> List[Dict[str, Any]]:
        """Identify conversations that ended without resolution"""
        incomplete_ideas = []
        
        for conv in conversations:
            if len(conv.messages) < 2:
                continue
                
            last_user_message = None
            last_assistant_message = None
            
            # Find last messages from each participant
            for msg in reversed(conv.messages):
                if msg.message_type == 'user' and not last_user_message:
                    last_user_message = msg
                elif msg.message_type == 'assistant' and not last_assistant_message:
                    last_assistant_message = msg
                
                if last_user_message and last_assistant_message:
                    break
            
            # Check for incompleteness indicators
            if self._is_incomplete_conversation(conv, last_user_message, last_assistant_message):
                incomplete_ideas.append({
                    'conversation_id': conv.conversation_id,
                    'title': conv.title,
                    'last_activity': conv.updated_at,
                    'incomplete_reason': self._determine_incomplete_reason(conv),
                    'potential_next_steps': self._suggest_next_steps(conv),
                    'key_concepts': self._extract_conversation_concepts(conv)
                })
        
        return incomplete_ideas
    
    def _extract_decision_points(self, messages: List[ChatMessage]) -> List[Dict[str, Any]]:
        """Extract decision points and choices made"""
        decision_indicators = [
            'decided to', 'chose to', 'will use', 'going with', 'selected',
            'option', 'alternative', 'instead of', 'rather than'
        ]
        
        decision_points = []
        for message in messages:
            content_lower = message.content.lower()
            
            for indicator in decision_indicators:
                if indicator in content_lower:
                    # Extract context around decision
                    sentences = message.content.split('.')
                    for i, sentence in enumerate(sentences):
                        if indicator in sentence.lower():
                            context = '. '.join(sentences[max(0, i-1):i+2])
                            decision_points.append({
                                'decision_text': sentence.strip(),
                                'context': context,
                                'timestamp': message.timestamp,
                                'sender': message.sender,
                                'confidence': self._calculate_decision_confidence(sentence)
                            })
                            break
        
        return decision_points
    
    def _calculate_concept_confidence(self, chunk) -> float:
        """Calculate confidence score for extracted concept"""
        # Simple heuristic - can be improved with ML models
        score = 0.5
        
        # Longer chunks are more likely to be meaningful concepts
        if len(chunk.text.split()) > 2:
            score += 0.2
        
        # Technical terms often have higher confidence
        if any(char.isupper() for char in chunk.text):
            score += 0.1
        
        # Named entities have higher confidence
        if chunk.label_ in ['ORG', 'PRODUCT', 'PERSON']:
            score += 0.2
        
        return min(score, 1.0)
    
    def _rank_concepts(self, concepts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Rank concepts by importance and frequency"""
        from collections import Counter
        
        # Count concept frequencies
        concept_counts = Counter(concept['text'] for concept in concepts)
        
        # Calculate importance scores
        ranked_concepts = []
        for concept_text, count in concept_counts.most_common():
            # Find representative example
            example = next(c for c in concepts if c['text'] == concept_text)
            
            importance_score = (
                count * 0.4 +  # Frequency
                example['confidence'] * 0.3 +  # Confidence
                len(concept_text.split()) * 0.2 +  # Complexity
                (1.0 if count > 1 else 0.5) * 0.1  # Recurrence bonus
            )
            
            ranked_concepts.append({
                'concept': concept_text,
                'frequency': count,
                'importance_score': importance_score,
                'example_context': example['context'][:200] + '...',
                'first_mentioned': min(c['timestamp'] for c in concepts if c['text'] == concept_text),
                'last_mentioned': max(c['timestamp'] for c in concepts if c['text'] == concept_text)
            })
        
        return sorted(ranked_concepts, key=lambda x: x['importance_score'], reverse=True)
    
    def _find_common_patterns(self, texts: List[str]) -> List[Dict[str, Any]]:
        """Find common patterns in text collections"""
        if not texts:
            return []
        
        # Use TF-IDF to find common phrases
        try:
            tfidf_matrix = self.tfidf.fit_transform(texts)
            feature_names = self.tfidf.get_feature_names_out()
            
            # Get average TF-IDF scores
            mean_scores = np.mean(tfidf_matrix.toarray(), axis=0)
            
            # Get top patterns
            top_indices = np.argsort(mean_scores)[-20:][::-1]
            
            patterns = []
            for idx in top_indices:
                if mean_scores[idx] > 0.1:  # Threshold for significance
                    patterns.append({
                        'pattern': feature_names[idx],
                        'score': float(mean_scores[idx]),
                        'frequency': sum(1 for text in texts if feature_names[idx] in text.lower())
                    })
            
            return patterns
        except:
            return []
    
    def _generate_topic_summary(self, messages: List[ChatMessage]) -> str:
        """Generate a summary for a topic cluster"""
        # Simple extractive summary - take first sentences from diverse messages
        sentences = []
        for msg in messages[:5]:  # Limit to first 5 messages
            first_sentence = msg.content.split('.')[0].strip()
            if len(first_sentence) > 20:
                sentences.append(first_sentence)
        
        return '. '.join(sentences[:3]) + '.'
    
    def _extract_topic_keywords(self, messages: List[ChatMessage]) -> List[str]:
        """Extract keywords for a topic"""
        text = ' '.join(msg.content for msg in messages)
        doc = self.nlp(text)
        
        # Extract significant nouns and adjectives
        keywords = []
        for token in doc:
            if (token.pos_ in ['NOUN', 'ADJ'] and 
                not token.is_stop and 
                not token.is_punct and 
                len(token.text) > 3):
                keywords.append(token.lemma_.lower())
        
        # Return most frequent keywords
        from collections import Counter
        return [word for word, count in Counter(keywords).most_common(10)]
    
    def _is_incomplete_conversation(self, conv: ChatConversation, 
                                   last_user_msg: ChatMessage, 
                                   last_assistant_msg: ChatMessage) -> bool:
        """Determine if a conversation is incomplete"""
        if not last_user_msg or not last_assistant_msg:
            return True
        
        # Check if last user message was a question without follow-up
        if ('?' in last_user_msg.content and 
            last_user_msg.timestamp > last_assistant_msg.timestamp):
            return True
        
        # Check for incomplete indicators in last messages
        incomplete_indicators = [
            'let me think', 'i need to', 'will get back', 'later',
            'incomplete', 'unfinished', 'continue', 'more on this'
        ]
        
        recent_content = (last_user_msg.content + ' ' + last_assistant_msg.content).lower()
        return any(indicator in recent_content for indicator in incomplete_indicators)
    
    def _determine_incomplete_reason(self, conv: ChatConversation) -> str:
        """Determine why a conversation is incomplete"""
        if len(conv.messages) < 3:
            return "Conversation too short"
        
        last_messages = conv.messages[-3:]
        last_content = ' '.join(msg.content for msg in last_messages).lower()
        
        if 'question' in last_content or '?' in last_content:
            return "Unanswered question"
        elif any(word in last_content for word in ['continue', 'more', 'next']):
            return "Explicit continuation needed"
        elif any(word in last_content for word in ['think', 'consider', 'research']):
            return "Further research required"
        else:
            return "Discussion ended abruptly"
    
    def _suggest_next_steps(self, conv: ChatConversation) -> List[str]:
        """Suggest potential next steps for incomplete conversations"""
        last_content = ' '.join(msg.content for msg in conv.messages[-2:]).lower()
        
        suggestions = []
        
        if 'question' in last_content or '?' in last_content:
            suggestions.append("Answer the pending question")
        
        if any(word in last_content for word in ['implement', 'build', 'create']):
            suggestions.append("Begin implementation")
        
        if any(word in last_content for word in ['research', 'investigate', 'explore']):
            suggestions.append("Conduct further research")
        
        if any(word in last_content for word in ['decide', 'choose', 'select']):
            suggestions.append("Make a decision on options discussed")
        
        if not suggestions:
            suggestions.append("Review and continue the discussion")
        
        return suggestions
    
    def _extract_conversation_concepts(self, conv: ChatConversation) -> List[str]:
        """Extract key concepts from a single conversation"""
        all_text = ' '.join(msg.content for msg in conv.messages)
        doc = self.nlp(all_text)
        
        concepts = []
        for chunk in doc.noun_chunks:
            if len(chunk.text.split()) > 1 and len(chunk.text) > 5:
                concepts.append(chunk.text.lower())
        
        # Return unique concepts, sorted by length (longer = more specific)
        unique_concepts = list(set(concepts))
        return sorted(unique_concepts, key=len, reverse=True)[:10]
    
    def _calculate_decision_confidence(self, sentence: str) -> float:
        """Calculate confidence that a sentence contains a decision"""
        decision_words = ['decided', 'chose', 'selected', 'will use', 'going with']
        uncertainty_words = ['maybe', 'might', 'possibly', 'perhaps', 'could']
        
        confidence = 0.5
        
        sentence_lower = sentence.lower()
        
        # Increase confidence for strong decision words
        for word in decision_words:
            if word in sentence_lower:
                confidence += 0.2
        
        # Decrease confidence for uncertainty words
        for word in uncertainty_words:
            if word in sentence_lower:
                confidence -= 0.1
        
        return max(0.1, min(1.0, confidence))


# Relationship mapping implementation
def _map_relationships(self, messages: List[ChatMessage]) -> Dict[str, Any]:
    """Map relationships between concepts, entities, and ideas"""
    relationships = {
        'concept_cooccurrence': {},
        'temporal_relationships': [],
        'causal_relationships': [],
        'dependency_chains': []
    }
    
    # Extract concepts from all messages
    all_concepts = []
    for message in messages:
        doc = self.nlp(message.content)
        message_concepts = [chunk.text.lower() for chunk in doc.noun_chunks 
                          if len(chunk.text.split()) > 1]
        all_concepts.append({
            'timestamp': message.timestamp,
            'concepts': message_concepts,
            'message': message
        })
    
    # Find concept co-occurrences
    from itertools import combinations
    for msg_data in all_concepts:
        for concept1, concept2 in combinations(msg_data['concepts'], 2):
            key = tuple(sorted([concept1, concept2]))
            if key not in relationships['concept_cooccurrence']:
                relationships['concept_cooccurrence'][key] = 0
            relationships['concept_cooccurrence'][key] += 1
    
    # Find temporal relationships (concepts that appear in sequence)
    for i in range(len(all_concepts) - 1):
        current_concepts = set(all_concepts[i]['concepts'])
        next_concepts = set(all_concepts[i + 1]['concepts'])
        
        if current_concepts and next_concepts:
            time_diff = (all_concepts[i + 1]['timestamp'] - 
                        all_concepts[i]['timestamp']).total_seconds() / 3600  # hours
            
            if time_diff < 24:  # Within 24 hours
                relationships['temporal_relationships'].append({
                    'from_concepts': list(current_concepts)[:3],
                    'to_concepts': list(next_concepts)[:3],
                    'time_difference_hours': time_diff
                })
    
    return relationships

def _analyze_temporal_patterns(self, conversations: List[ChatConversation]) -> Dict[str, Any]:
    """Analyze temporal patterns in conversations"""
    import pandas as pd
    from collections import defaultdict
    
    # Collect temporal data
    temporal_data = []
    for conv in conversations:
        for msg in conv.messages:
            temporal_data.append({
                'timestamp': msg.timestamp,
                'hour': msg.timestamp.hour,
                'day_of_week': msg.timestamp.weekday(),
                'sender': msg.sender,
                'conversation_id': conv.conversation_id,
                'content_length': len(msg.content)
            })
    
    if not temporal_data:
        return {}
    
    df = pd.DataFrame(temporal_data)
    
    patterns = {
        'activity_by_hour': df.groupby('hour').size().to_dict(),
        'activity_by_day': df.groupby('day_of_week').size().to_dict(),
        'conversation_durations': [],
        'response_patterns': [],
        'topic_evolution': []
    }
    
    # Calculate conversation durations
    for conv in conversations:
        if len(conv.messages) > 1:
            duration = (conv.messages[-1].timestamp - conv.messages[0].timestamp).total_seconds() / 3600
            patterns['conversation_durations'].append({
                'conversation_id': conv.conversation_id,
                'duration_hours': duration,
                'message_count': len(conv.messages)
            })
    
    return patterns
```

---

## PHASE 4: VECTOR DATABASE SETUP

### Embedding Generation
```python
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings
import uuid
from typing import List, Dict, Any

class EmbeddingManager:
    """Manage embeddings for chat intelligence"""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)
        self.client = chromadb.Client(Settings(
            chroma_db_impl="duckdb+parquet",
            persist_directory="./chroma_db"
        ))
    
    def create_collection(self, collection_name: str) -> chromadb.Collection:
        """Create or get a collection for embeddings"""
        try:
            collection = self.client.create_collection(
                name=collection_name,
                metadata={"hnsw:space": "cosine"}
            )
        except:
            collection = self.client.get_collection(name=collection_name)
        
        return collection
    
    def embed_conversations(self, conversations: List[ChatConversation]) -> Dict[str, Any]:
        """Generate embeddings for conversations and store in vector DB"""
        
        # Create collections for different granularities
        message_collection = self.create_collection("messages")
        conversation_collection = self.create_collection("conversations")
        concept_collection = self.create_collection("concepts")
        
        # Process messages
        message_embeddings = []
        message_texts = []
        message_metadata = []
        message_ids = []
        
        for conv in conversations:
            # Conversation-level embedding
            conv_text = f"{conv.title}\n" + "\n".join(msg.content for msg in conv.messages[:5])
            conv_embedding = self.model.encode(conv_text)
            
            conversation_collection.add(
                embeddings=[conv_embedding.tolist()],
                documents=[conv_text],
                metadatas=[{
                    "conversation_id": conv.conversation_id,
                    "title": conv.title,
                    "platform": conv.platform,
                    "message_count": len(conv.messages),
                    "created_at": conv.created_at.isoformat()
                }],
                ids=[conv.conversation_id]
            )
            
            # Message-level embeddings
            for msg in conv.messages:
                if len(msg.content.strip()) > 10:  # Skip very short messages
                    message_texts.append(msg.content)
                    message_metadata.append({
                        "message_id": msg.id,
                        "conversation_id": conv.conversation_id,
                        "sender": msg.sender,
                        "message_type": msg.message_type,
                        "timestamp": msg.timestamp.isoformat(),
                        "conversation_title": conv.title
                    })
                    message_ids.append(f"{conv.conversation_id}_{msg.id}")
        
        # Batch generate message embeddings
        if message_texts:
            embeddings = self.model.encode(message_texts, batch_size=32)
            message_collection.add(
                embeddings=embeddings.tolist(),
                documents=message_texts,
                metadatas=message_metadata,
                ids=message_ids
            )
        
        return {
            "message_count": len(message_texts),
            "conversation_count": len(conversations),
            "collections_created": ["messages", "conversations", "concepts"]
        }
    
    def embed_intelligence(self, intelligence: Dict[str, Any]) -> Dict[str, Any]:
        """Embed extracted intelligence patterns"""
        concept_collection = self.create_collection("concepts")
        
        # Embed concepts
        if 'concepts' in intelligence:
            concept_texts = []
            concept_metadata = []
            concept_ids = []
            
            for concept in intelligence['concepts'][:100]:  # Limit to top 100
                concept_text = f"{concept['concept']}: {concept['example_context']}"
                concept_texts.append(concept_text)
                concept_metadata.append({
                    "concept": concept['concept'],
                    "frequency": concept['frequency'],
                    "importance_score": concept['importance_score'],
                    "type": "extracted_concept"
                })
                concept_ids.append(str(uuid.uuid4()))
            
            if concept_texts:
                embeddings = self.model.encode(concept_texts)
                concept_collection.add(
                    embeddings=embeddings.tolist(),
                    documents=concept_texts,
                    metadatas=concept_metadata,
                    ids=concept_ids
                )
        
        return {"concepts_embedded": len(concept_texts) if concept_texts else 0}


class VectorSearchEngine:
    """Search engine for chat intelligence"""
    
    def __init__(self, embedding_manager: EmbeddingManager):
        self.embedding_manager = embedding_manager
        self.model = embedding_manager.model
        self.client = embedding_manager.client
    
    def search_messages(self, query: str, limit: int = 10, 
                       conversation_id: str = None) -> List[Dict[str, Any]]:
        """Search for relevant messages"""
        collection = self.client.get_collection("messages")
        
        # Generate query embedding
        query_embedding = self.model.encode(query)
        
        # Build where clause for filtering
        where_clause = {}
        if conversation_id:
            where_clause["conversation_id"] = conversation_id
        
        # Perform search
        results = collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=limit,
            where=where_clause if where_clause else None
        )
        
        # Format results
        search_results = []
        for i in range(len(results['ids'][0])):
            search_results.append({
                'id': results['ids'][0][i],
                'content': results['documents'][0][i],
                'metadata': results['metadatas'][0][i],
                'similarity_score': 1 - results['distances'][0][i]  # Convert distance to similarity
            })
        
        return search_results
    
    def search_conversations(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Search for relevant conversations"""
        collection = self.client.get_collection("conversations")
        
        query_embedding = self.model.encode(query)
        
        results = collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=limit
        )
        
        search_results = []
        for i in range(len(results['ids'][0])):
            search_results.append({
                'conversation_id': results['ids'][0][i],
                'content': results['documents'][0][i],
                'metadata': results['metadatas'][0][i],
                'similarity_score': 1 - results['distances'][0][i]
            })
        
        return search_results
    
    def search_concepts(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Search for relevant concepts"""
        collection = self.client.get_collection("concepts")
        
        query_embedding = self.model.encode(query)
        
        results = collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=limit
        )
        
        search_results = []
        for i in range(len(results['ids'][0])):
            search_results.append({
                'id': results['ids'][0][i],
                'content': results['documents'][0][i],
                'metadata': results['metadatas'][0][i],
                'similarity_score': 1 - results['distances'][0][i]
            })
        
        return search_results
```

---

## PHASE 5: API IMPLEMENTATION

### FastAPI Server
```python
from fastapi import FastAPI, HTTPException, UploadFile, File, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import json
import tempfile
import os

app = FastAPI(title="Chat Archive Intelligence API", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
processor = ChatArchiveProcessor()
extractor = IntelligenceExtractor()
embedding_manager = EmbeddingManager()
search_engine = VectorSearchEngine(embedding_manager)

# Pydantic models
class SearchQuery(BaseModel):
    query: str
    limit: Optional[int] = 10
    conversation_id: Optional[str] = None

class SearchResponse(BaseModel):
    results: List[Dict[str, Any]]
    total_results: int
    query: str

@app.post("/upload/chat-archive")
async def upload_chat_archive(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    platform: Optional[str] = None
):
    """Upload and process a chat archive file"""
    
    if not file.filename.endswith('.json'):
        raise HTTPException(status_code=400, detail="Only JSON files are supported")
    
    # Save uploaded file temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix='.json') as temp_file:
        content = await file.read()
        temp_file.write(content)
        temp_file_path = temp_file.name
    
    try:
        # Process the file
        conversations = processor.process_file(temp_file_path, platform)
        
        # Extract intelligence in background
        background_tasks.add_task(process_intelligence_background, conversations)
        
        return {
            "status": "uploaded",
            "filename": file.filename,
            "conversations_found": len(conversations),
            "processing_status": "started"
        }
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error processing file: {str(e)}")
    
    finally:
        # Clean up temporary file
        os.unlink(temp_file_path)

async def process_intelligence_background(conversations: List[ChatConversation]):
    """Background task to extract intelligence and generate embeddings"""
    try:
        # Extract intelligence
        intelligence = extractor.extract_intelligence(conversations)
        
        # Generate embeddings
        embedding_manager.embed_conversations(conversations)
        embedding_manager.embed_intelligence(intelligence)
        
        print(f"Processed {len(conversations)} conversations successfully")
    
    except Exception as e:
        print(f"Background processing error: {e}")

@app.post("/search/messages", response_model=SearchResponse)
async def search_messages(query_data: SearchQuery):
    """Search for relevant messages"""
    try:
        results = search_engine.search_messages(
            query_data.query,
            limit=query_data.limit,
            conversation_id=query_data.conversation_id
        )
        
        return SearchResponse(
            results=results,
            total_results=len(results),
            query=query_data.query
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search error: {str(e)}")

@app.post("/search/conversations", response_model=SearchResponse)
async def search_conversations(query_data: SearchQuery):
    """Search for relevant conversations"""
    try:
        results = search_engine.search_conversations(
            query_data.query,
            limit=query_data.limit
        )
        
        return SearchResponse(
            results=results,
            total_results=len(results),
            query=query_data.query
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search error: {str(e)}")

@app.post("/search/concepts", response_model=SearchResponse)
async def search_concepts(query_data: SearchQuery):
    """Search for relevant concepts"""
    try:
        results = search_engine.search_concepts(
            query_data.query,
            limit=query_data.limit
        )
        
        return SearchResponse(
            results=results,
            total_results=len(results),
            query=query_data.query
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search error: {str(e)}")

@app.get("/intelligence/summary")
async def get_intelligence_summary():
    """Get summary of extracted intelligence"""
    try:
        # This would typically be cached or stored in a database
        collections = ["messages", "conversations", "concepts"]
        summary = {}
        
        for collection_name in collections:
            try:
                collection = embedding_manager.client.get_collection(collection_name)
                summary[collection_name] = collection.count()
            except:
                summary[collection_name] = 0
        
        return {
            "status": "active",
            "collections": summary,
            "total_items": sum(summary.values())
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting summary: {str(e)}")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Chat Archive Intelligence API",
        "version": "1.0.0"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

---

## PHASE 6: TESTING IMPLEMENTATION

### Unit Tests
```python
import unittest
from unittest.mock import Mock, patch
import tempfile
import json
from datetime import datetime

class TestChatArchiveProcessor(unittest.TestCase):
    """Test suite for ChatArchiveProcessor"""
    
    def setUp(self):
        self.processor = ChatArchiveProcessor()
    
    def test_chatgpt_format_detection(self):
        """Test ChatGPT format detection"""
        sample_data = [
            {
                "id": "test-conv-1",
                "title": "Test Conversation",
                "create_time": 1640995200,
                "mapping": {
                    "node1": {
                        "message": {
                            "id": "msg1",
                            "author": {"role": "user"},
                            "content": {"parts": ["Hello"]},
                            "create_time": 1640995200
                        }
                    }
                }
            }
        ]
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(sample_data, f)
            temp_path = f.name
        
        try:
            conversations = self.processor.process_file(temp_path, 'chatgpt')
            self.assertEqual(len(conversations), 1)
            self.assertEqual(conversations[0].title, "Test Conversation")
        finally:
            import os
            os.unlink(temp_path)
    
    def test_intelligence_extraction(self):
        """Test intelligence extraction"""
        # Create mock conversations
        mock_message = ChatMessage(
            id="msg1",
            timestamp=datetime.now(),
            sender="user",
            content="I want to build a machine learning model for text classification",
            message_type="user",
            metadata={}
        )
        
        mock_conversation = ChatConversation(
            conversation_id="conv1",
            title="ML Project",
            created_at=datetime.now(),
            updated_at=datetime.now(),
            messages=[mock_message],
            metadata={},
            platform="test"
        )
        
        extractor = IntelligenceExtractor()
        intelligence = extractor.extract_intelligence([mock_conversation])
        
        self.assertIn('concepts', intelligence)
        self.assertIn('patterns', intelligence)
        self.assertIn('entities', intelligence)

class TestEmbeddingManager(unittest.TestCase):
    """Test suite for EmbeddingManager"""
    
    def setUp(self):
        self.embedding_manager = EmbeddingManager()
    
    def test_embedding_generation(self):
        """Test embedding generation"""
        test_text = "This is a test message for embedding generation"
        embedding = self.embedding_manager.model.encode(test_text)
        
        self.assertIsNotNone(embedding)
        self.assertEqual(len(embedding), 384)  # MiniLM model dimension

class TestVectorSearch(unittest.TestCase):
    """Test suite for VectorSearchEngine"""
    
    def setUp(self):
        self.embedding_manager = EmbeddingManager()
        self.search_engine = VectorSearchEngine(self.embedding_manager)
    
    @patch('chromadb.Client')
    def test_search_messages(self, mock_client):
        """Test message search functionality"""
        # Mock the collection and search results
        mock_collection = Mock()
        mock_collection.query.return_value = {
            'ids': [['msg1', 'msg2']],
            'documents': [['Test message 1', 'Test message 2']],
            'metadatas': [[{'sender': 'user'}, {'sender': 'assistant'}]],
            'distances': [[0.1, 0.2]]
        }
        
        mock_client.get_collection.return_value = mock_collection
        self.search_engine.client = mock_client
        
        results = self.search_engine.search_messages("test query")
        
        self.assertEqual(len(results), 2)
        self.assertGreater(results[0]['similarity_score'], results[1]['similarity_score'])

if __name__ == '__main__':
    unittest.main()
```

---

## PHASE 7: DEPLOYMENT CONFIGURATION

### Docker Compose Setup
```yaml
version: '3.8'

services:
  rag-api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - ENVIRONMENT=production
      - CHROMA_PERSIST_DIRECTORY=/data/chroma
    volumes:
      - ./data:/data
      - ./logs:/app/logs
    depends_on:
      - redis
      - postgres
    restart: unless-stopped
  
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    restart: unless-stopped
  
  postgres:
    image: postgres:15
    environment:
      - POSTGRES_DB=intelligence_db
      - POSTGRES_USER=intelligence_user
      - POSTGRES_PASSWORD=secure_password
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: unless-stopped
  
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - rag-api
    restart: unless-stopped

volumes:
  redis_data:
  postgres_data:
```

### Production Configuration
```python
# config.py
import os
from typing import Optional

class Settings:
    """Application settings"""
    
    # Environment
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    DEBUG: bool = ENVIRONMENT == "development"
    
    # API Configuration
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("API_PORT", "8000"))
    API_WORKERS: int = int(os.getenv("API_WORKERS", "4"))
    
    # Database Configuration
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://intelligence_user:secure_password@postgres:5432/intelligence_db")
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://redis:6379/0")
    
    # Vector Database
    CHROMA_PERSIST_DIRECTORY: str = os.getenv("CHROMA_PERSIST_DIRECTORY", "./chroma_db")
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    
    # Processing Limits
    MAX_FILE_SIZE: int = int(os.getenv("MAX_FILE_SIZE", "100"))  # MB
    MAX_CONVERSATIONS_PER_UPLOAD: int = int(os.getenv("MAX_CONVERSATIONS_PER_UPLOAD", "1000"))
    BATCH_SIZE: int = int(os.getenv("BATCH_SIZE", "32"))
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    ALLOWED_ORIGINS: list = os.getenv("ALLOWED_ORIGINS", "*").split(",")
    
    # Monitoring
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    ENABLE_METRICS: bool = os.getenv("ENABLE_METRICS", "true").lower() == "true"

settings = Settings()
```

---

## PHASE 8: MONITORING AND LOGGING

### Logging Configuration
```python
import structlog
import logging
from prometheus_client import Counter, Histogram, Gauge, start_http_server
import time
from functools import wraps

# Configure structured logging
logging.basicConfig(
    format="%(message)s",
    stream=sys.stdout,
    level=getattr(logging, settings.LOG_LEVEL.upper())
)

structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

# Prometheus metrics
REQUEST_COUNT = Counter('http_requests_total', 'Total HTTP requests', ['method', 'endpoint', 'status'])
REQUEST_DURATION = Histogram('http_request_duration_seconds', 'HTTP request duration')
PROCESSING_TIME = Histogram('processing_time_seconds', 'Time spent processing requests', ['operation'])
ACTIVE_CONNECTIONS = Gauge('active_connections', 'Number of active connections')
EMBEDDINGS_GENERATED = Counter('embeddings_generated_total', 'Total embeddings generated')
INTELLIGENCE_EXTRACTIONS = Counter('intelligence_extractions_total', 'Total intelligence extractions')

def monitor_performance(operation_name: str):
    """Decorator to monitor function performance"""
    def decorator(func):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = await func(*args, **kwargs)
                PROCESSING_TIME.labels(operation=operation_name).observe(time.time() - start_time)
                logger.info("Operation completed", operation=operation_name, duration=time.time() - start_time)
                return result
            except Exception as e:
                logger.error("Operation failed", operation=operation_name, error=str(e), duration=time.time() - start_time)
                raise
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                PROCESSING_TIME.labels(operation=operation_name).observe(time.time() - start_time)
                logger.info("Operation completed", operation=operation_name, duration=time.time() - start_time)
                return result
            except Exception as e:
                logger.error("Operation failed", operation=operation_name, error=str(e), duration=time.time() - start_time)
                raise
        
        return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper
    return decorator

# Start metrics server
if settings.ENABLE_METRICS:
    start_http_server(9090)
```

### Health Check Implementation
```python
from fastapi import APIRouter
from typing import Dict, Any
import asyncio
import time

health_router = APIRouter()

class HealthChecker:
    """Comprehensive health checking"""
    
    def __init__(self):
        self.start_time = time.time()
    
    async def check_database_health(self) -> Dict[str, Any]:
        """Check database connectivity"""
        try:
            # Test ChromaDB
            collection = embedding_manager.client.get_collection("messages")
            chroma_status = "healthy"
            chroma_count = collection.count()
        except Exception as e:
            chroma_status = f"unhealthy: {str(e)}"
            chroma_count = 0
        
        return {
            "chroma_db": {
                "status": chroma_status,
                "document_count": chroma_count
            }
        }
    
    async def check_dependencies(self) -> Dict[str, Any]:
        """Check external dependencies"""
        dependencies = {}
        
        # Test embedding model
        try:
            test_embedding = embedding_manager.model.encode("test")
            dependencies["embedding_model"] = {
                "status": "healthy",
                "model_name": embedding_manager.model._modules['0'].auto_model.config.name_or_path
            }
        except Exception as e:
            dependencies["embedding_model"] = {
                "status": f"unhealthy: {str(e)}",
                "model_name": "unknown"
            }
        
        return dependencies
    
    def get_system_info(self) -> Dict[str, Any]:
        """Get system information"""
        import psutil
        
        return {
            "uptime_seconds": time.time() - self.start_time,
            "cpu_percent": psutil.cpu_percent(),
            "memory_percent": psutil.virtual_memory().percent,
            "disk_percent": psutil.disk_usage('/').percent
        }

health_checker = HealthChecker()

@health_router.get("/health")
async def health_check():
    """Basic health check"""
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "service": "RAG Pipeline"
    }

@health_router.get("/health/detailed")
async def detailed_health_check():
    """Detailed health check with dependencies"""
    try:
        database_health = await health_checker.check_database_health()
        dependency_health = await health_checker.check_dependencies()
        system_info = health_checker.get_system_info()
        
        overall_status = "healthy"
        for db_info in database_health.values():
            if "unhealthy" in str(db_info.get("status", "")):
                overall_status = "degraded"
        
        for dep_info in dependency_health.values():
            if "unhealthy" in str(dep_info.get("status", "")):
                overall_status = "degraded"
        
        return {
            "status": overall_status,
            "timestamp": time.time(),
            "databases": database_health,
            "dependencies": dependency_health,
            "system": system_info
        }
    
    except Exception as e:
        return {
            "status": "unhealthy",
            "timestamp": time.time(),
            "error": str(e)
        }

@health_router.get("/metrics")
async def get_metrics():
    """Get application metrics"""
    return {
        "requests_total": REQUEST_COUNT._value.sum(),
        "embeddings_generated": EMBEDDINGS_GENERATED._value.sum(),
        "intelligence_extractions": INTELLIGENCE_EXTRACTIONS._value.sum(),
        "active_connections": ACTIVE_CONNECTIONS._value.get()
    }
```

---

## USAGE EXAMPLES

### Basic Usage
```python
# Example: Processing chat archives and searching
import asyncio

async def main():
    # Initialize components
    processor = ChatArchiveProcessor()
    extractor = IntelligenceExtractor()
    embedding_manager = EmbeddingManager()
    search_engine = VectorSearchEngine(embedding_manager)
    
    # Process chat archive
    conversations = processor.process_file("chatgpt_export.json", "chatgpt")
    print(f"Processed {len(conversations)} conversations")
    
    # Extract intelligence
    intelligence = extractor.extract_intelligence(conversations)
    print(f"Extracted {len(intelligence['concepts'])} concepts")
    
    # Generate embeddings
    embed_result = embedding_manager.embed_conversations(conversations)
    print(f"Generated embeddings for {embed_result['message_count']} messages")
    
    # Search for relevant information
    results = search_engine.search_messages("machine learning project ideas")
    for result in results[:3]:
        print(f"Found: {result['content'][:100]}... (Score: {result['similarity_score']:.3f})")

if __name__ == "__main__":
    asyncio.run(main())
```

### API Usage Examples
```python
import requests
import json

# Upload chat archive
with open("chatgpt_export.json", "rb") as f:
    files = {"file": f}
    response = requests.post("http://localhost:8000/upload/chat-archive", files=files)
    print(response.json())

# Search for messages
search_data = {
    "query": "python programming tips",
    "limit": 5
}
response = requests.post("http://localhost:8000/search/messages", json=search_data)
results = response.json()

for result in results["results"]:
    print(f"Message: {result['content'][:100]}...")
    print(f"Score: {result['similarity_score']:.3f}")
    print(f"Metadata: {result['metadata']}")
    print("-" * 50)
```

---

## PERFORMANCE OPTIMIZATION

### Batch Processing Optimization
```python
class BatchProcessor:
    """Optimized batch processing for large datasets"""
    
    def __init__(self, batch_size: int = 32):
        self.batch_size = batch_size
    
    async def process_conversations_batch(self, conversations: List[ChatConversation]) -> Dict[str, Any]:
        """Process conversations in optimized batches"""
        
        total_conversations = len(conversations)
        processed_count = 0
        
        # Process in batches
        for i in range(0, total_conversations, self.batch_size):
            batch = conversations[i:i + self.batch_size]
            
            # Process batch
            await self._process_single_batch(batch)
            
            processed_count += len(batch)
            progress = (processed_count / total_conversations) * 100
            
            logger.info("Batch processing progress", 
                       processed=processed_count, 
                       total=total_conversations, 
                       progress_percent=progress)
        
        return {
            "total_processed": processed_count,
            "batches_processed": (total_conversations + self.batch_size - 1) // self.batch_size
        }
    
    async def _process_single_batch(self, batch: List[ChatConversation]):
        """Process a single batch of conversations"""
        
        # Extract intelligence for batch
        intelligence = extractor.extract_intelligence(batch)
        
        # Generate embeddings in parallel
        embedding_tasks = [
            embedding_manager.embed_conversations(batch),
            embedding_manager.embed_intelligence(intelligence)
        ]
        
        await asyncio.gather(*embedding_tasks)

# Memory optimization for large files
class MemoryOptimizedProcessor:
    """Memory-efficient processing for large chat archives"""
    
    def __init__(self, max_memory_mb: int = 1024):
        self.max_memory_mb = max_memory_mb
        self.current_memory_usage = 0
    
    def process_large_file(self, file_path: str, chunk_size: int = 100) -> Iterator[List[ChatConversation]]:
        """Process large files in memory-efficient chunks"""
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Process in chunks
        for i in range(0, len(data), chunk_size):
            chunk_data = data[i:i + chunk_size]
            conversations = []
            
            for conv_data in chunk_data:
                conversation = self._parse_conversation_lightweight(conv_data)
                if conversation:
                    conversations.append(conversation)
            
            yield conversations
            
            # Memory cleanup
            del conversations, chunk_data
            import gc
            gc.collect()
```

This comprehensive RAG pipeline implementation guide provides everything needed to build a production-ready chat archive intelligence extraction system. The modular design allows for easy customization and scaling based on specific requirements.