# CHAT ARCHIVE EXTRACTION AUTOMATION SCRIPTS
## Automated Project Concept Discovery & Documentation Generation

### OVERVIEW

These automation scripts implement the extraction methodology outlined in your documentation framework, automatically discovering project concepts, incomplete ideas, and intelligence patterns from chat archives.

---

## CORE EXTRACTION ENGINE

### Intelligent Concept Extractor
```python
import json
import re
import spacy
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Any, Set, Tuple
from collections import defaultdict, Counter
from dataclasses import dataclass, asdict
import networkx as nx
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import DBSCAN
from sentence_transformers import SentenceTransformer
import numpy as np

@dataclass
class ProjectConcept:
    """Structured representation of an extracted project concept"""
    concept_id: str
    title: str
    description: str
    category: str  # 'incomplete_idea', 'feature_request', 'problem_statement', etc.
    confidence_score: float
    first_mentioned: datetime
    last_mentioned: datetime
    conversation_ids: List[str]
    key_messages: List[str]
    related_concepts: List[str]
    technical_requirements: List[str]
    business_value: str
    complexity_estimate: str
    status: str  # 'discovered', 'analyzed', 'documented'

@dataclass
class ConversationThread:
    """Represents a conversation thread with context"""
    thread_id: str
    messages: List[Dict[str, Any]]
    start_time: datetime
    end_time: datetime
    participants: List[str]
    topic_keywords: List[str]
    sentiment_flow: List[float]
    is_complete: bool
    completion_confidence: float

class IntelligentConceptExtractor:
    """Advanced concept extraction using NLP and pattern recognition"""
    
    def __init__(self):
        self.nlp = spacy.load("en_core_web_sm")
        self.sentence_model = SentenceTransformer('all-MiniLM-L6-v2')
        self.tfidf = TfidfVectorizer(max_features=1000, stop_words='english')
        
        # Extraction patterns
        self.project_indicators = [
            r"want to build", r"thinking of creating", r"project idea",
            r"building a", r"working on", r"developing", r"implementing"
        ]
        
        self.incomplete_indicators = [
            r"will continue", r"more on this later", r"need to think",
            r"haven't finished", r"incomplete", r"to be continued"
        ]
        
        self.feature_patterns = [
            r"would be nice to", r"feature request", r"could add",
            r"enhancement", r"improvement", r"should have"
        ]
        
        self.problem_patterns = [
            r"problem with", r"issue is", r"challenge", r"difficulty",
            r"struggling with", r"pain point", r"blocker"
        ]
    
    def extract_all_concepts(self, conversations: List[Dict[str, Any]]) -> Dict[str, List[ProjectConcept]]:
        """Main extraction pipeline - extracts all types of project concepts"""
        
        # Parse conversations into structured format
        threads = self._parse_conversation_threads(conversations)
        
        # Extract different types of concepts
        concepts = {
            'incomplete_ideas': self._extract_incomplete_ideas(threads),
            'feature_requests': self._extract_feature_requests(threads),
            'problem_statements': self._extract_problem_statements(threads),
            'solution_approaches': self._extract_solution_approaches(threads),
            'technical_decisions': self._extract_technical_decisions(threads),
            'learning_moments': self._extract_learning_moments(threads)
        }
        
        # Find relationships between concepts
        self._map_concept_relationships(concepts)
        
        # Score and rank concepts
        self._score_concept_importance(concepts)
        
        return concepts
    
    def _parse_conversation_threads(self, conversations: List[Dict[str, Any]]) -> List[ConversationThread]:
        """Parse raw conversations into structured threads"""
        threads = []
        
        for conv in conversations:
            if not conv.get('mapping'):
                continue
            
            # Extract messages in chronological order
            messages = []
            for node_id, node_data in conv['mapping'].items():
                if node_data.get('message'):
                    msg_data = node_data['message']
                    if msg_data.get('content', {}).get('parts'):
                        content = ' '.join(str(part) for part in msg_data['content']['parts'])
                        messages.append({
                            'id': node_id,
                            'content': content,
                            'role': msg_data.get('author', {}).get('role', 'unknown'),
                            'timestamp': datetime.fromtimestamp(msg_data.get('create_time', 0)),
                            'parent_id': node_data.get('parent')
                        })
            
            if messages:
                # Sort by timestamp
                messages.sort(key=lambda x: x['timestamp'])
                
                # Analyze conversation completeness
                is_complete, completion_confidence = self._analyze_conversation_completeness(messages)
                
                # Extract topic keywords
                topic_keywords = self._extract_topic_keywords(messages)
                
                thread = ConversationThread(
                    thread_id=conv.get('id', 'unknown'),
                    messages=messages,
                    start_time=messages[0]['timestamp'],
                    end_time=messages[-1]['timestamp'],
                    participants=list(set(msg['role'] for msg in messages)),
                    topic_keywords=topic_keywords,
                    sentiment_flow=self._analyze_sentiment_flow(messages),
                    is_complete=is_complete,
                    completion_confidence=completion_confidence
                )
                
                threads.append(thread)
        
        return threads
    
    def _extract_incomplete_ideas(self, threads: List[ConversationThread]) -> List[ProjectConcept]:
        """Extract incomplete project ideas from conversation threads"""
        incomplete_concepts = []
        
        for thread in threads:
            if not thread.is_complete and thread.completion_confidence < 0.7:
                
                # Look for project-related content
                project_messages = []
                for msg in thread.messages:
                    if any(re.search(pattern, msg['content'].lower()) for pattern in self.project_indicators):
                        project_messages.append(msg)
                
                if project_messages:
                    # Extract the main concept
                    concept_text = self._extract_main_concept(project_messages)
                    
                    if concept_text:
                        # Analyze technical requirements
                        tech_requirements = self._extract_technical_requirements(project_messages)
                        
                        # Estimate business value
                        business_value = self._estimate_business_value(project_messages)
                        
                        # Assess complexity
                        complexity = self._estimate_complexity(project_messages)
                        
                        concept = ProjectConcept(
                            concept_id=f"incomplete_{thread.thread_id}",
                            title=self._generate_concept_title(concept_text),
                            description=concept_text,
                            category='incomplete_idea',
                            confidence_score=self._calculate_concept_confidence(project_messages, thread),
                            first_mentioned=thread.start_time,
                            last_mentioned=thread.end_time,
                            conversation_ids=[thread.thread_id],
                            key_messages=[msg['content'][:200] + '...' for msg in project_messages[:3]],
                            related_concepts=[],  # Will be populated later
                            technical_requirements=tech_requirements,
                            business_value=business_value,
                            complexity_estimate=complexity,
                            status='discovered'
                        )
                        
                        incomplete_concepts.append(concept)
        
        return incomplete_concepts
    
    def _extract_feature_requests(self, threads: List[ConversationThread]) -> List[ProjectConcept]:
        """Extract feature requests and enhancement ideas"""
        feature_concepts = []
        
        for thread in threads:
            feature_messages = []
            
            for msg in thread.messages:
                if any(re.search(pattern, msg['content'].lower()) for pattern in self.feature_patterns):
                    feature_messages.append(msg)
            
            if feature_messages:
                # Group related feature discussions
                feature_groups = self._group_related_messages(feature_messages)
                
                for group in feature_groups:
                    feature_description = self._synthesize_feature_description(group)
                    
                    if len(feature_description) > 50:  # Meaningful feature descriptions
                        concept = ProjectConcept(
                            concept_id=f"feature_{thread.thread_id}_{len(feature_concepts)}",
                            title=self._generate_feature_title(feature_description),
                            description=feature_description,
                            category='feature_request',
                            confidence_score=self._calculate_feature_confidence(group),
                            first_mentioned=min(msg['timestamp'] for msg in group),
                            last_mentioned=max(msg['timestamp'] for msg in group),
                            conversation_ids=[thread.thread_id],
                            key_messages=[msg['content'][:150] + '...' for msg in group[:2]],
                            related_concepts=[],
                            technical_requirements=self._extract_technical_requirements(group),
                            business_value=self._estimate_business_value(group),
                            complexity_estimate=self._estimate_complexity(group),
                            status='discovered'
                        )
                        
                        feature_concepts.append(concept)
        
        return feature_concepts
    
    def _extract_problem_statements(self, threads: List[ConversationThread]) -> List[ProjectConcept]:
        """Extract problem statements and pain points"""
        problem_concepts = []
        
        for thread in threads:
            problem_messages = []
            
            for msg in thread.messages:
                if any(re.search(pattern, msg['content'].lower()) for pattern in self.problem_patterns):
                    problem_messages.append(msg)
            
            if problem_messages:
                # Analyze problem context
                problem_context = self._analyze_problem_context(problem_messages, thread)
                
                if problem_context['severity'] > 0.5:  # Significant problems only
                    concept = ProjectConcept(
                        concept_id=f"problem_{thread.thread_id}",
                        title=problem_context['title'],
                        description=problem_context['description'],
                        category='problem_statement',
                        confidence_score=problem_context['severity'],
                        first_mentioned=thread.start_time,
                        last_mentioned=thread.end_time,
                        conversation_ids=[thread.thread_id],
                        key_messages=problem_context['key_messages'],
                        related_concepts=[],
                        technical_requirements=problem_context['technical_aspects'],
                        business_value=problem_context['impact_assessment'],
                        complexity_estimate=problem_context['solution_complexity'],
                        status='discovered'
                    )
                    
                    problem_concepts.append(concept)
        
        return problem_concepts
    
    def _extract_solution_approaches(self, threads: List[ConversationThread]) -> List[ProjectConcept]:
        """Extract solution approaches and implementation strategies"""
        solution_concepts = []
        
        solution_indicators = [
            r"solution would be", r"approach is to", r"way to solve",
            r"implementation plan", r"strategy", r"method"
        ]
        
        for thread in threads:
            solution_messages = []
            
            for msg in thread.messages:
                if any(re.search(pattern, msg['content'].lower()) for pattern in solution_indicators):
                    solution_messages.append(msg)
            
            if solution_messages:
                # Extract solution details
                solution_analysis = self._analyze_solution_approach(solution_messages, thread)
                
                if solution_analysis['completeness'] > 0.6:
                    concept = ProjectConcept(
                        concept_id=f"solution_{thread.thread_id}",
                        title=solution_analysis['title'],
                        description=solution_analysis['description'],
                        category='solution_approach',
                        confidence_score=solution_analysis['completeness'],
                        first_mentioned=thread.start_time,
                        last_mentioned=thread.end_time,
                        conversation_ids=[thread.thread_id],
                        key_messages=solution_analysis['key_messages'],
                        related_concepts=[],
                        technical_requirements=solution_analysis['technical_details'],
                        business_value=solution_analysis['expected_benefits'],
                        complexity_estimate=solution_analysis['implementation_complexity'],
                        status='discovered'
                    )
                    
                    solution_concepts.append(concept)
        
        return solution_concepts
    
    def _extract_technical_decisions(self, threads: List[ConversationThread]) -> List[ProjectConcept]:
        """Extract technical decisions and architecture choices"""
        decision_concepts = []
        
        decision_indicators = [
            r"decided to use", r"chose", r"going with", r"selected",
            r"architecture", r"framework", r"technology stack"
        ]
        
        for thread in threads:
            decision_messages = []
            
            for msg in thread.messages:
                if any(re.search(pattern, msg['content'].lower()) for pattern in decision_indicators):
                    decision_messages.append(msg)
            
            if decision_messages:
                # Analyze decision context
                decision_analysis = self._analyze_technical_decision(decision_messages, thread)
                
                concept = ProjectConcept(
                    concept_id=f"decision_{thread.thread_id}",
                    title=decision_analysis['title'],
                    description=decision_analysis['description'],
                    category='technical_decision',
                    confidence_score=decision_analysis['confidence'],
                    first_mentioned=thread.start_time,
                    last_mentioned=thread.end_time,
                    conversation_ids=[thread.thread_id],
                    key_messages=decision_analysis['key_messages'],
                    related_concepts=[],
                    technical_requirements=decision_analysis['technical_implications'],
                    business_value=decision_analysis['business_rationale'],
                    complexity_estimate=decision_analysis['implementation_impact'],
                    status='discovered'
                )
                
                decision_concepts.append(concept)
        
        return decision_concepts
    
    def _extract_learning_moments(self, threads: List[ConversationThread]) -> List[ProjectConcept]:
        """Extract learning moments and insights"""
        learning_concepts = []
        
        learning_indicators = [
            r"learned that", r"insight", r"realized", r"discovered",
            r"mistake was", r"lesson learned", r"now understand"
        ]
        
        for thread in threads:
            learning_messages = []
            
            for msg in thread.messages:
                if any(re.search(pattern, msg['content'].lower()) for pattern in learning_indicators):
                    learning_messages.append(msg)
            
            if learning_messages:
                # Extract learning insights
                learning_analysis = self._analyze_learning_moments(learning_messages, thread)
                
                concept = ProjectConcept(
                    concept_id=f"learning_{thread.thread_id}",
                    title=learning_analysis['title'],
                    description=learning_analysis['insight'],
                    category='learning_moment',
                    confidence_score=learning_analysis['significance'],
                    first_mentioned=thread.start_time,
                    last_mentioned=thread.end_time,
                    conversation_ids=[thread.thread_id],
                    key_messages=learning_analysis['key_messages'],
                    related_concepts=[],
                    technical_requirements=learning_analysis['technical_implications'],
                    business_value=learning_analysis['value_gained'],
                    complexity_estimate='low',  # Learning moments are typically insights
                    status='discovered'
                )
                
                learning_concepts.append(concept)
        
        return learning_concepts
    
    # Helper methods for analysis
    def _analyze_conversation_completeness(self, messages: List[Dict[str, Any]]) -> Tuple[bool, float]:
        """Analyze if a conversation reached a natural conclusion"""
        if len(messages) < 2:
            return False, 0.0
        
        last_messages = messages[-3:] if len(messages) >= 3 else messages
        last_content = ' '.join(msg['content'] for msg in last_messages).lower()
        
        # Completion indicators
        completion_indicators = [
            'thanks', 'perfect', 'great', 'solved', 'complete', 'done',
            'that works', 'exactly what i needed', 'makes sense now'
        ]
        
        # Incompletion indicators
        incompletion_indicators = [
            'continue', 'more on this', 'will think about', 'later',
            'need to research', 'unfinished', 'incomplete', 'to be continued'
        ]
        
        completion_score = sum(1 for indicator in completion_indicators if indicator in last_content)
        incompletion_score = sum(1 for indicator in incompletion_indicators if indicator in last_content)
        
        # Check for unanswered questions
        question_count = last_content.count('?')
        
        # Calculate completeness confidence
        confidence = (completion_score - incompletion_score - question_count * 0.5) / len(last_messages)
        confidence = max(0.0, min(1.0, confidence + 0.5))  # Normalize to 0-1
        
        is_complete = confidence > 0.6
        
        return is_complete, confidence
    
    def _extract_topic_keywords(self, messages: List[Dict[str, Any]]) -> List[str]:
        """Extract key topics from conversation messages"""
        all_text = ' '.join(msg['content'] for msg in messages)
        
        # Use spaCy for entity and keyword extraction
        doc = self.nlp(all_text)
        
        keywords = []
        
        # Extract entities
        for ent in doc.ents:
            if ent.label_ in ['ORG', 'PRODUCT', 'TECH', 'PERSON']:
                keywords.append(ent.text.lower())
        
        # Extract important noun phrases
        for chunk in doc.noun_chunks:
            if len(chunk.text.split()) > 1 and len(chunk.text) > 5:
                keywords.append(chunk.text.lower())
        
        # Use TF-IDF for additional keywords
        try:
            tfidf_matrix = self.tfidf.fit_transform([all_text])
            feature_names = self.tfidf.get_feature_names_out()
            tfidf_scores = tfidf_matrix.toarray()[0]
            
            # Get top TF-IDF terms
            top_indices = np.argsort(tfidf_scores)[-10:][::-1]
            for idx in top_indices:
                if tfidf_scores[idx] > 0.1:
                    keywords.append(feature_names[idx])
        except:
            pass
        
        # Return unique keywords, sorted by frequency
        return list(dict.fromkeys(keywords))[:10]
    
    def _analyze_sentiment_flow(self, messages: List[Dict[str, Any]]) -> List[float]:
        """Analyze sentiment flow throughout conversation"""
        # Simple sentiment analysis based on keywords
        positive_words = ['good', 'great', 'excellent', 'perfect', 'thanks', 'helpful']
        negative_words = ['problem', 'issue', 'error', 'wrong', 'difficult', 'confused']
        
        sentiment_scores = []
        
        for msg in messages:
            content_lower = msg['content'].lower()
            
            positive_count = sum(1 for word in positive_words if word in content_lower)
            negative_count = sum(1 for word in negative_words if word in content_lower)
            
            # Simple sentiment score
            sentiment = (positive_count - negative_count) / max(len(content_lower.split()), 1)
            sentiment_scores.append(max(-1.0, min(1.0, sentiment)))
        
        return sentiment_scores
    
    def _extract_main_concept(self, messages: List[Dict[str, Any]]) -> str:
        """Extract the main concept from project-related messages"""
        # Combine all project messages
        combined_text = ' '.join(msg['content'] for msg in messages)
        
        # Extract the most significant sentences
        sentences = combined_text.split('.')
        
        # Find sentences with project indicators
        project_sentences = []
        for sentence in sentences:
            if any(re.search(pattern, sentence.lower()) for pattern in self.project_indicators):
                project_sentences.append(sentence.strip())
        
        # Return the most descriptive project sentence
        if project_sentences:
            # Choose the longest meaningful sentence
            best_sentence = max(project_sentences, key=lambda x: len(x.split()) if len(x) > 20 else 0)
            return best_sentence
        
        return combined_text[:300] + '...'  # Fallback to first 300 chars
    
    def _extract_technical_requirements(self, messages: List[Dict[str, Any]]) -> List[str]:
        """Extract technical requirements from messages"""
        tech_patterns = [
            r"need to use", r"requires?", r"depends? on", r"built with",
            r"framework", r"library", r"database", r"api", r"server"
        ]
        
        requirements = []
        
        for msg in messages:
            content = msg['content']
            doc = self.nlp(content)
            
            # Look for technical entities
            for ent in doc.ents:
                if ent.label_ in ['ORG', 'PRODUCT'] and len(ent.text) > 2:
                    # Check if it's mentioned in a technical context
                    for pattern in tech_patterns:
                        if re.search(f"{pattern}.*{ent.text}", content.lower()) or \
                           re.search(f"{ent.text}.*{pattern}", content.lower()):
                            requirements.append(ent.text)
            
            # Extract explicit requirements
            for pattern in tech_patterns:
                matches = re.finditer(pattern + r"[^.]*", content.lower())
                for match in matches:
                    req_text = match.group().strip()
                    if len(req_text) > 10:
                        requirements.append(req_text)
        
        return list(set(requirements))[:10]  # Unique requirements, max 10
    
    def _estimate_business_value(self, messages: List[Dict[str, Any]]) -> str:
        """Estimate business value from message content"""
        value_indicators = {
            'high': ['save time', 'increase efficiency', 'reduce cost', 'automate', 'scale'],
            'medium': ['improve', 'enhance', 'optimize', 'better', 'faster'],
            'low': ['nice to have', 'convenience', 'minor improvement']
        }
        
        combined_text = ' '.join(msg['content'] for msg in messages).lower()
        
        scores = {}
        for level, indicators in value_indicators.items():
            scores[level] = sum(1 for indicator in indicators if indicator in combined_text)
        
        # Return the level with highest score
        if scores['high'] > 0:
            return 'high'
        elif scores['medium'] > 0:
            return 'medium'
        else:
            return 'low'
    
    def _estimate_complexity(self, messages: List[Dict[str, Any]]) -> str:
        """Estimate implementation complexity"""
        complexity_indicators = {
            'high': ['complex', 'difficult', 'challenging', 'advanced', 'sophisticated'],
            'medium': ['moderate', 'standard', 'typical', 'normal'],
            'low': ['simple', 'easy', 'basic', 'straightforward', 'quick']
        }
        
        combined_text = ' '.join(msg['content'] for msg in messages).lower()
        
        scores = {}
        for level, indicators in complexity_indicators.items():
            scores[level] = sum(1 for indicator in indicators if indicator in combined_text)
        
        # Also consider technical requirements count
        tech_req_count = len(self._extract_technical_requirements(messages))
        
        if scores['high'] > 0 or tech_req_count > 5:
            return 'high'
        elif scores['medium'] > 0 or tech_req_count > 2:
            return 'medium'
        else:
            return 'low'
    
    def _calculate_concept_confidence(self, messages: List[Dict[str, Any]], thread: ConversationThread) -> float:
        """Calculate confidence score for extracted concept"""
        factors = {
            'message_count': min(len(messages) / 5, 1.0) * 0.2,
            'detail_level': min(sum(len(msg['content']) for msg in messages) / 1000, 1.0) * 0.3,
            'thread_completeness': thread.completion_confidence * 0.2,
            'keyword_density': self._calculate_keyword_density(messages) * 0.3
        }
        
        return sum(factors.values())
    
    def _calculate_keyword_density(self, messages: List[Dict[str, Any]]) -> float:
        """Calculate density of relevant keywords"""
        combined_text = ' '.join(msg['content'] for msg in messages).lower()
        
        relevant_keywords = [
            'project', 'idea', 'build', 'create', 'develop', 'implement',
            'feature', 'functionality', 'system', 'application', 'tool'
        ]
        
        word_count = len(combined_text.split())
        keyword_count = sum(1 for keyword in relevant_keywords if keyword in combined_text)
        
        return min(keyword_count / max(word_count, 1) * 100, 1.0)
    
    def _generate_concept_title(self, concept_text: str) -> str:
        """Generate a concise title for a concept"""
        # Extract the main action and object
        doc = self.nlp(concept_text)
        
        # Look for verb + object patterns
        title_parts = []
        
        for token in doc:
            if token.pos_ == 'VERB' and not token.is_stop:
                title_parts.append(token.lemma_)
                break
        
        # Add main noun phrases
        for chunk in doc.noun_chunks:
            if len(chunk.text.split()) <= 3 and len(title_parts) < 5:
                title_parts.append(chunk.text)
        
        title = ' '.join(title_parts[:4])  # Max 4 parts
        
        # Capitalize properly
        return title.title() if title else "Extracted Concept"


# Relationship Mapping and Analysis
def _map_concept_relationships(self, concepts: Dict[str, List[ProjectConcept]]):
    """Map relationships between extracted concepts"""
    
    all_concepts = []
    for concept_list in concepts.values():
        all_concepts.extend(concept_list)
    
    # Create embeddings for concept descriptions
    descriptions = [concept.description for concept in all_concepts]
    embeddings = self.sentence_model.encode(descriptions)
    
    # Calculate similarity matrix
    from sklearn.metrics.pairwise import cosine_similarity
    similarity_matrix = cosine_similarity(embeddings)
    
    # Find related concepts (similarity > threshold)
    threshold = 0.6
    
    for i, concept in enumerate(all_concepts):
        related_indices = np.where(similarity_matrix[i] > threshold)[0]
        related_concepts = []
        
        for j in related_indices:
            if i != j:  # Don't include self
                related_concepts.append(all_concepts[j].concept_id)
        
        concept.related_concepts = related_concepts[:5]  # Max 5 related concepts


def _score_concept_importance(self, concepts: Dict[str, List[ProjectConcept]]):
    """Score and rank concepts by importance"""
    
    for category, concept_list in concepts.items():
        for concept in concept_list:
            importance_factors = {
                'confidence': concept.confidence_score * 0.3,
                'business_value': self._value_to_score(concept.business_value) * 0.25,
                'complexity_feasibility': (1.0 - self._complexity_to_score(concept.complexity_estimate)) * 0.2,
                'recency': self._calculate_recency_score(concept.last_mentioned) * 0.15,
                'completeness': self._calculate_completeness_score(concept) * 0.1
            }
            
            # Calculate weighted importance score
            importance_score = sum(importance_factors.values())
            
            # Store in metadata for sorting
            if not hasattr(concept, 'importance_score'):
                concept.importance_score = importance_score
        
        # Sort concepts by importance
        concept_list.sort(key=lambda x: getattr(x, 'importance_score', 0), reverse=True)


def _value_to_score(self, value: str) -> float:
    """Convert business value to numeric score"""
    value_map = {'high': 1.0, 'medium': 0.6, 'low': 0.3}
    return value_map.get(value.lower(), 0.5)


def _complexity_to_score(self, complexity: str) -> float:
    """Convert complexity to numeric score"""
    complexity_map = {'high': 1.0, 'medium': 0.6, 'low': 0.3}
    return complexity_map.get(complexity.lower(), 0.5)


def _calculate_recency_score(self, last_mentioned: datetime) -> float:
    """Calculate recency score (more recent = higher score)"""
    days_ago = (datetime.now() - last_mentioned).days
    return max(0.0, 1.0 - (days_ago / 365))  # Score decreases over a year


def _calculate_completeness_score(self, concept: ProjectConcept) -> float:
    """Calculate how complete/detailed a concept is"""
    factors = {
        'description_length': min(len(concept.description) / 500, 1.0),
        'tech_requirements': min(len(concept.technical_requirements) / 5, 1.0),
        'has_business_value': 1.0 if concept.business_value != 'unknown' else 0.0,
        'related_concepts': min(len(concept.related_concepts) / 3, 1.0)
    }
    
    return sum(factors.values()) / len(factors)


# Additional helper methods for feature extraction
def _group_related_messages(self, messages: List[Dict[str, Any]]) -> List[List[Dict[str, Any]]]:
    """Group related messages together"""
    if len(messages) <= 1:
        return [messages]
    
    # Simple grouping by time proximity and content similarity
    groups = []
    current_group = [messages[0]]
    
    for i in range(1, len(messages)):
        prev_msg = messages[i-1]
        curr_msg = messages[i]
        
        # Check time proximity (within 1 hour)
        time_diff = (curr_msg['timestamp'] - prev_msg['timestamp']).total_seconds() / 3600
        
        # Check content similarity (simple word overlap)
        prev_words = set(prev_msg['content'].lower().split())
        curr_words = set(curr_msg['content'].lower().split())
        overlap = len(prev_words & curr_words) / max(len(prev_words | curr_words), 1)
        
        if time_diff < 1 and overlap > 0.2:
            current_group.append(curr_msg)
        else:
            groups.append(current_group)
            current_group = [curr_msg]
    
    if current_group:
        groups.append(current_group)
    
    return groups


def _synthesize_feature_description(self, messages: List[Dict[str, Any]]) -> str:
    """Synthesize a coherent feature description from multiple messages"""
    # Combine all feature-related sentences
    feature_sentences = []
    
    for msg in messages:
        sentences = msg['content'].split('.')
        for sentence in sentences:
            if any(pattern in sentence.lower() for pattern in self.feature_patterns):
                feature_sentences.append(sentence.strip())
    
    # Create coherent description
    if feature_sentences:
        # Remove duplicates while preserving order
        unique_sentences = []
        seen = set()
        for sentence in feature_sentences:
            if sentence not in seen:
                unique_sentences.append(sentence)
                seen.add(sentence)
        
        return '. '.join(unique_sentences[:3])  # Max 3 sentences
    
    return ' '.join(msg['content'] for msg in messages)[:200] + '...'


def _calculate_feature_confidence(self, messages: List[Dict[str, Any]]) -> float:
    """Calculate confidence for feature extraction"""
    # Factors: explicit feature language, detail level, user engagement
    
    explicit_feature_count = 0
    total_words = 0
    
    for msg in messages:
        content_lower = msg['content'].lower()
        explicit_feature_count += sum(1 for pattern in self.feature_patterns 
                                    if re.search(pattern, content_lower))
        total_words += len(msg['content'].split())
    
    # Calculate confidence based on explicit mentions and detail
    explicit_score = min(explicit_feature_count / len(messages), 1.0) * 0.6
    detail_score = min(total_words / 100, 1.0) * 0.4
    
    return explicit_score + detail_score


def _analyze_problem_context(self, messages: List[Dict[str, Any]], 
                           thread: ConversationThread) -> Dict[str, Any]:
    """Analyze problem context and severity"""
    
    # Combine problem messages
    problem_text = ' '.join(msg['content'] for msg in messages)
    
    # Assess severity based on language
    severity_indicators = {
        'critical': ['critical', 'urgent', 'blocking', 'broken', 'failing'],
        'high': ['important', 'significant', 'major', 'serious'],
        'medium': ['moderate', 'noticeable', 'affecting'],
        'low': ['minor', 'small', 'slight', 'cosmetic']
    }
    
    severity_score = 0.0
    problem_text_lower = problem_text.lower()
    
    for level, indicators in severity_indicators.items():
        level_score = {'critical': 1.0, 'high': 0.8, 'medium': 0.6, 'low': 0.4}[level]
        if any(indicator in problem_text_lower for indicator in indicators):
            severity_score = max(severity_score, level_score)
    
    # Generate problem summary
    problem_sentences = []
    for msg in messages:
        sentences = msg['content'].split('.')
        for sentence in sentences:
            if any(re.search(pattern, sentence.lower()) for pattern in self.problem_patterns):
                problem_sentences.append(sentence.strip())
    
    # Extract key technical aspects
    doc = self.nlp(problem_text)
    technical_entities = [ent.text for ent in doc.ents 
                        if ent.label_ in ['ORG', 'PRODUCT', 'TECH']]
    
    return {
        'title': f"Problem: {problem_sentences[0][:50]}..." if problem_sentences else "Identified Problem",
        'description': '. '.join(problem_sentences[:2]) if problem_sentences else problem_text[:300],
        'severity': severity_score,
        'key_messages': [msg['content'][:150] + '...' for msg in messages[:2]],
        'technical_aspects': technical_entities[:5],
        'impact_assessment': self._assess_problem_impact(problem_text),
        'solution_complexity': self._estimate_solution_complexity(problem_text)
    }


def _assess_problem_impact(self, problem_text: str) -> str:
    """Assess the business impact of a problem"""
    impact_indicators = {
        'high': ['productivity', 'revenue', 'customer', 'business', 'workflow'],
        'medium': ['efficiency', 'performance', 'user experience', 'process'],
        'low': ['convenience', 'minor', 'cosmetic', 'preference']
    }
    
    problem_lower = problem_text.lower()
    
    for level, indicators in impact_indicators.items():
        if any(indicator in problem_lower for indicator in indicators):
            return level
    
    return 'medium'  # Default


def _estimate_solution_complexity(self, problem_text: str) -> str:
    """Estimate complexity of solving the problem"""
    complexity_indicators = {
        'high': ['architecture', 'system', 'complex', 'multiple', 'integration'],
        'medium': ['configuration', 'setup', 'modification', 'update'],
        'low': ['setting', 'parameter', 'option', 'simple', 'quick']
    }
    
    problem_lower = problem_text.lower()
    
    for level, indicators in complexity_indicators.items():
        if any(indicator in problem_lower for indicator in indicators):
            return level
    
    return 'medium'  # Default
```

---

## AUTOMATED DOCUMENTATION GENERATOR

### Document Template Engine
```python
from jinja2 import Template
from datetime import datetime
import os

class DocumentationGenerator:
    """Generate documentation from extracted concepts"""
    
    def __init__(self):
        self.templates = self._load_templates()
    
    def generate_project_manifest(self, concepts: Dict[str, List[ProjectConcept]]) -> str:
        """Generate PROJECT_MANIFEST.md from extracted concepts"""
        
        # Analyze concepts to generate manifest content
        analysis = self._analyze_concept_collection(concepts)
        
        template = self.templates['project_manifest']
        
        return template.render(
            project_name=analysis['suggested_project_name'],
            mission_statement=analysis['mission_statement'],
            success_metrics=analysis['success_metrics'],
            key_concepts=analysis['top_concepts'],
            incomplete_ideas=concepts.get('incomplete_ideas', [])[:5],
            feature_requests=concepts.get('feature_requests', [])[:10],
            technical_decisions=concepts.get('technical_decisions', []),
            generated_date=datetime.now().strftime('%Y-%m-%d'),
            total_concepts=sum(len(concept_list) for concept_list in concepts.values())
        )
    
    def generate_requirements_matrix(self, concepts: Dict[str, List[ProjectConcept]]) -> str:
        """Generate REQUIREMENTS_MATRIX.md from concepts"""
        
        # Convert concepts to requirements
        requirements = self._concepts_to_requirements(concepts)
        
        template = self.templates['requirements_matrix']
        
        return template.render(
            functional_requirements=requirements['functional'],
            non_functional_requirements=requirements['non_functional'],
            business_requirements=requirements['business'],
            technical_requirements=requirements['technical'],
            generated_date=datetime.now().strftime('%Y-%m-%d')
        )
    
    def generate_architecture_overview(self, concepts: Dict[str, List[ProjectConcept]]) -> str:
        """Generate ARCHITECTURE.md overview from technical concepts"""
        
        # Extract architectural insights
        arch_analysis = self._analyze_architecture_concepts(concepts)
        
        template = self.templates['architecture']
        
        return template.render(
            system_components=arch_analysis['components'],
            technology_stack=arch_analysis['technologies'],
            technical_decisions=concepts.get('technical_decisions', []),
            integration_points=arch_analysis['integrations'],
            generated_date=datetime.now().strftime('%Y-%m-%d')
        )
    
    def _load_templates(self) -> Dict[str, Template]:
        """Load Jinja2 templates for document generation"""
        
        templates = {}
        
        # Project Manifest Template
        templates['project_manifest'] = Template('''# PROJECT MANIFEST
## {{ project_name }}

**Generated from Chat Archive Analysis on {{ generated_date }}**
**Total Concepts Analyzed: {{ total_concepts }}**

---

## CORE MISSION STATEMENT

{{ mission_statement }}

---

## SUCCESS METRICS

{% for metric in success_metrics %}
- **{{ metric.category }}**: {{ metric.description }}
  - Target: {{ metric.target }}
  - Measurement: {{ metric.measurement }}
{% endfor %}

---

## KEY CONCEPTS DISCOVERED

{% for concept in key_concepts %}
### {{ concept.title }}
- **Category**: {{ concept.category }}
- **Confidence**: {{ "%.1f" | format(concept.confidence_score * 100) }}%
- **Description**: {{ concept.description[:200] }}{% if concept.description|length > 200 %}...{% endif %}
- **Business Value**: {{ concept.business_value }}
- **Complexity**: {{ concept.complexity_estimate }}

{% endfor %}

---

## INCOMPLETE IDEAS REQUIRING ATTENTION

{% for idea in incomplete_ideas %}
### {{ idea.title }}
- **Last Discussed**: {{ idea.last_mentioned.strftime('%Y-%m-%d') }}
- **Completion Status**: {{ "%.1f" | format(idea.confidence_score * 100) }}% developed
- **Next Steps**: 
  {% for req in idea.technical_requirements[:3] %}
  - {{ req }}
  {% endfor %}

{% endfor %}

---

## PRIORITIZED FEATURE REQUESTS

{% for feature in feature_requests %}
### {{ feature.title }}
- **Priority**: {{ feature.business_value }} value, {{ feature.complexity_estimate }} complexity
- **Description**: {{ feature.description[:150] }}{% if feature.description|length > 150 %}...{% endif %}

{% endfor %}

---

## TECHNICAL DECISIONS MADE

{% for decision in technical_decisions %}
### {{ decision.title }}
- **Decision Date**: {{ decision.last_mentioned.strftime('%Y-%m-%d') }}
- **Rationale**: {{ decision.description[:200] }}{% if decision.description|length > 200 %}...{% endif %}
- **Impact**: {{ decision.business_value }}

{% endfor %}

---

## NEXT ACTIONS

Based on the analysis of your chat archives, here are the recommended next steps:

1. **Address Incomplete Ideas**: Review and continue development of the {{ incomplete_ideas|length }} incomplete project concepts
2. **Prioritize Features**: Implement high-value, low-complexity features first
3. **Document Decisions**: Formalize the technical decisions that were made in conversations
4. **Resource Planning**: Allocate resources based on complexity estimates

*This document was automatically generated from {{ total_concepts }} extracted concepts across multiple chat conversations.*
''')

        # Requirements Matrix Template  
        templates['requirements_matrix'] = Template('''# REQUIREMENTS MATRIX
## Extracted from Chat Archive Analysis

**Generated on {{ generated_date }}**

---

## FUNCTIONAL REQUIREMENTS

| ID | Requirement | Priority | Source | Acceptance Criteria |
|----|-------------|----------|--------|-------------------|
{% for req in functional_requirements %}
| FR-{{ "%03d" | format(loop.index) }} | {{ req.title }} | {{ req.priority }} | {{ req.source }} | {{ req.acceptance_criteria }} |
{% endfor %}

---

## NON-FUNCTIONAL REQUIREMENTS

| ID | Requirement | Category | Priority | Measurement |
|----|-------------|----------|----------|-------------|
{% for req in non_functional_requirements %}
| NFR-{{ "%03d" | format(loop.index) }} | {{ req.title }} | {{ req.category }} | {{ req.priority }} | {{ req.measurement }} |
{% endfor %}

---

## BUSINESS REQUIREMENTS

| ID | Requirement | Business Value | Stakeholder | Success Metric |
|----|-------------|----------------|-------------|----------------|
{% for req in business_requirements %}
| BR-{{ "%03d" | format(loop.index) }} | {{ req.title }} | {{ req.business_value }} | {{ req.stakeholder }} | {{ req.success_metric }} |
{% endfor %}

---

## TECHNICAL REQUIREMENTS

| ID | Requirement | Technology | Complexity | Dependencies |
|----|-------------|------------|------------|--------------|
{% for req in technical_requirements %}
| TR-{{ "%03d" | format(loop.index) }} | {{ req.title }} | {{ req.technology }} | {{ req.complexity }} | {{ req.dependencies }} |
{% endfor %}

---

## TRACEABILITY MATRIX

| Concept ID | Functional Req | Business Req | Technical Req | Implementation Status |
|------------|---------------|--------------|---------------|---------------------|
{% for trace in traceability_matrix %}
| {{ trace.concept_id }} | {{ trace.functional_req }} | {{ trace.business_req }} | {{ trace.technical_req }} | {{ trace.status }} |
{% endfor %}

*This requirements matrix was automatically generated from chat archive analysis and should be reviewed and validated by stakeholders.*
''')

        return templates
    
    def _analyze_concept_collection(self, concepts: Dict[str, List[ProjectConcept]]) -> Dict[str, Any]:
        """Analyze the collection of concepts to generate insights"""
        
        all_concepts = []
        for concept_list in concepts.values():
            all_concepts.extend(concept_list)
        
        # Generate project name suggestion
        common_terms = self._extract_common_terms(all_concepts)
        suggested_name = f"{common_terms[0].title()} Intelligence System" if common_terms else "Chat Archive Intelligence System"
        
        # Generate mission statement
        mission_components = []
        if concepts.get('problem_statements'):
            mission_components.append("solve identified challenges")
        if concepts.get('feature_requests'):
            mission_components.append("deliver requested functionality")
        if concepts.get('incomplete_ideas'):
            mission_components.append("complete unfinished initiatives")
        
        mission_statement = f"Transform extracted insights from conversational data to {', '.join(mission_components)} and create an intelligent system that learns from historical interactions."
        
        # Generate success metrics
        success_metrics = [
            {
                'category': 'Intelligence Extraction',
                'description': 'Successfully extract and categorize project concepts',
                'target': f'{len(all_concepts)} concepts processed',
                'measurement': 'Number of actionable insights generated'
            },
            {
                'category': 'Implementation Success',
                'description': 'Convert incomplete ideas into working features',
                'target': f'{len(concepts.get("incomplete_ideas", []))} ideas completed',
                'measurement': 'Percentage of incomplete ideas implemented'
            },
            {
                'category': 'System Intelligence',
                'description': 'Create responsive and intelligent system behavior',
                'target': '90% user satisfaction with intelligent responses',
                'measurement': 'User feedback and system performance metrics'
            }
        ]
        
        # Get top concepts by importance
        top_concepts = sorted(all_concepts, 
                            key=lambda x: getattr(x, 'importance_score', 0), 
                            reverse=True)[:10]
        
        return {
            'suggested_project_name': suggested_name,
            'mission_statement': mission_statement,
            'success_metrics': success_metrics,
            'top_concepts': top_concepts,
            'common_terms': common_terms
        }
    
    def _extract_common_terms(self, concepts: List[ProjectConcept]) -> List[str]:
        """Extract common terms across all concepts"""
        
        all_text = ' '.join(concept.description for concept in concepts)
        
        # Use TF-IDF to find common important terms
        try:
            tfidf = TfidfVectorizer(max_features=20, stop_words='english', ngram_range=(1, 2))
            tfidf_matrix = tfidf.fit_transform([all_text])
            feature_names = tfidf.get_feature_names_out()
            
            # Get scores
            scores = tfidf_matrix.toarray()[0]
            
            # Return top terms
            top_indices = np.argsort(scores)[-10:][::-1]
            return [feature_names[idx] for idx in top_indices if scores[idx] > 0.1]
        
            