from flask import Flask, request, jsonify
import json
import random
import re
import string
from difflib import SequenceMatcher
from spellchecker import SpellChecker
from fuzzywuzzy import fuzz, process
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import PorterStemmer
import logging

app = Flask(__name__)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize NLP tools
spell = SpellChecker()
stemmer = PorterStemmer()

# Download required NLTK data
try:
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)
    stop_words = set(stopwords.words('english'))
except Exception as e:
    logger.warning(f"NLTK download failed: {e}. Using basic processing.")
    stop_words = set(['the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'])

class EnhancedChatbot:
    def __init__(self):
        self.intents_data = self.load_intents()
        self.preprocessed_patterns = self.preprocess_all_patterns()
        
    def load_intents(self):
        """Load intents data from JSON file"""
        try:
            with open('intents.json', 'r', encoding='utf-8') as file:
                data = json.load(file)
                logger.info(f"Loaded {len(data.get('intents', []))} intents successfully")
                return data
        except FileNotFoundError:
            logger.error("intents.json file not found!")
            return {"intents": []}
        except json.JSONDecodeError:
            logger.error("Invalid JSON format in intents.json!")
            return {"intents": []}

    def correct_spelling(self, text):
        """Correct spelling mistakes in the text"""
        words = text.split()
        corrected_words = []
        
        for word in words:
            # Remove punctuation for spell checking
            clean_word = word.strip(string.punctuation).lower()
            
            if clean_word and clean_word not in spell:
                # Get the most likely correction
                correction = spell.correction(clean_word)
                if correction:
                    # Preserve original case and punctuation
                    if word.isupper():
                        corrected_words.append(correction.upper())
                    elif word.istitle():
                        corrected_words.append(correction.capitalize())
                    else:
                        corrected_words.append(correction)
                else:
                    corrected_words.append(word)
            else:
                corrected_words.append(word)
        
        return ' '.join(corrected_words)

    def preprocess_text(self, text):
        """Preprocess text for better matching"""
        # Convert to lowercase
        text = text.lower()
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Tokenize
        try:
            tokens = word_tokenize(text)
        except:
            tokens = text.split()
        
        # Remove stopwords and punctuation
        tokens = [token for token in tokens if token not in stop_words and token.isalpha()]
        
        # Stem words
        stemmed_tokens = [stemmer.stem(token) for token in tokens]
        
        return ' '.join(stemmed_tokens), tokens

    def preprocess_all_patterns(self):
        """Preprocess all patterns for faster matching"""
        preprocessed = {}
        
        for intent in self.intents_data.get('intents', []):
            intent_tag = intent.get('tag', '')
            preprocessed[intent_tag] = []
            
            for pattern in intent.get('patterns', []):
                processed_text, original_tokens = self.preprocess_text(pattern)
                preprocessed[intent_tag].append({
                    'original': pattern,
                    'processed': processed_text,
                    'tokens': original_tokens
                })
        
        return preprocessed

    def calculate_advanced_similarity(self, user_text, pattern_data):
        """Calculate similarity using multiple algorithms"""
        user_processed, user_tokens = self.preprocess_text(user_text)
        pattern_processed = pattern_data['processed']
        pattern_tokens = pattern_data['tokens']
        
        # 1. Fuzzy string matching
        fuzzy_ratio = fuzz.ratio(user_processed, pattern_processed) / 100.0
        fuzzy_partial = fuzz.partial_ratio(user_processed, pattern_processed) / 100.0
        fuzzy_token_sort = fuzz.token_sort_ratio(user_processed, pattern_processed) / 100.0
        
        # 2. Token overlap
        user_set = set(user_tokens)
        pattern_set = set(pattern_tokens)
        if pattern_set:
            token_overlap = len(user_set.intersection(pattern_set)) / len(pattern_set)
        else:
            token_overlap = 0
        
        # 3. Sequence matching
        sequence_similarity = SequenceMatcher(None, user_processed, pattern_processed).ratio()
        
        # Weighted combination
        combined_score = (
            fuzzy_ratio * 0.25 +
            fuzzy_partial * 0.15 +
            fuzzy_token_sort * 0.25 +
            token_overlap * 0.25 +
            sequence_similarity * 0.10
        )
        
        return combined_score

    def find_best_response(self, user_message):
        """Find the best matching response with spell correction and advanced NLP"""
        original_message = user_message
        
        # Step 1: Correct spelling
        corrected_message = self.correct_spelling(user_message)
        spelling_corrected = corrected_message != user_message
        
        # Step 2: Find best match
        best_match = None
        best_score = 0
        best_pattern = ""
        
        for intent in self.intents_data.get('intents', []):
            intent_tag = intent.get('tag', '')
            
            if intent_tag in self.preprocessed_patterns:
                for pattern_data in self.preprocessed_patterns[intent_tag]:
                    # Calculate similarity
                    score = self.calculate_advanced_similarity(corrected_message, pattern_data)
                    
                    if score > best_score:
                        best_score = score
                        best_match = intent
                        best_pattern = pattern_data['original']
        
        # Step 3: Generate response
        if best_match and best_score > 0.4:  # Lowered threshold for better flexibility
            responses = best_match.get('responses', [])
            if responses:
                return {
                    'response': random.choice(responses),
                    'intent': best_match.get('tag', 'unknown'),
                    'confidence': round(best_score, 3),
                    'matched_pattern': best_pattern,
                    'spelling_corrected': spelling_corrected,
                    'original_message': original_message,
                    'corrected_message': corrected_message if spelling_corrected else None
                }
        
        # Step 4: Fallback with suggestions
        return self.generate_fallback_response(corrected_message, spelling_corrected, original_message)

    def generate_fallback_response(self, corrected_message, spelling_corrected, original_message):
        """Generate a helpful fallback response with suggestions"""
        # Try to find partial matches for suggestions
        suggestions = []
        
        for intent in self.intents_data.get('intents', []):
            intent_tag = intent.get('tag', '')
            if intent_tag in self.preprocessed_patterns:
                for pattern_data in self.preprocessed_patterns[intent_tag]:
                    score = self.calculate_advanced_similarity(corrected_message, pattern_data)
                    if 0.2 < score < 0.4:  # Partial matches
                        suggestions.append({
                            'suggestion': pattern_data['original'],
                            'intent': intent_tag,
                            'score': score
                        })
        
        # Sort suggestions by score
        suggestions.sort(key=lambda x: x['score'], reverse=True)
        suggestions = suggestions[:3]  # Top 3 suggestions
        
        fallback_message = "I'm sorry, I didn't understand that completely."
        
        if spelling_corrected:
            fallback_message += f" I noticed some spelling corrections in your message."
        
        if suggestions:
            fallback_message += " Did you mean to ask about:\n"
            for i, suggestion in enumerate(suggestions, 1):
                fallback_message += f"{i}. {suggestion['suggestion']}\n"
        else:
            fallback_message += " Could you please rephrase your question or try asking about:\n"
            fallback_message += "• Our products and services\n"
            fallback_message += "• Payment and shipping options\n"
            fallback_message += "• Account and order information\n"
            fallback_message += "• Technical support"
        
        return {
            'response': fallback_message,
            'intent': 'unknown',
            'confidence': 0.0,
            'matched_pattern': None,
            'spelling_corrected': spelling_corrected,
            'original_message': original_message,
            'corrected_message': corrected_message if spelling_corrected else None,
            'suggestions': [s['suggestion'] for s in suggestions]
        }

# Initialize the enhanced chatbot
chatbot = EnhancedChatbot()

@app.route('/')
def home():
    """Home page with API information"""
    return jsonify({
        'message': 'Enhanced Chatbot API with Spell Correction & NLP!',
        'features': [
            'Automatic spell correction',
            'Advanced fuzzy matching',
            'Natural language processing',
            'Intelligent suggestions',
            'Multiple similarity algorithms'
        ],
        'endpoints': {
            '/chat': 'POST - Send a message to the chatbot',
            '/intents': 'GET - Get all available intents',
            '/health': 'GET - Check API health',
            '/test-spelling': 'POST - Test spell correction'
        },
        'usage': {
            'chat_endpoint': {
                'method': 'POST',
                'url': '/chat',
                'body': {'message': 'your message here (spelling mistakes OK!)'},
                'example': 'curl -X POST -H "Content-Type: application/json" -d \'{"message":"Helo, can u help me?"}\' http://localhost:5000/chat'
            }
        }
    })

@app.route('/chat', methods=['POST'])
def chat():
    """Enhanced chat endpoint with spell correction and NLP"""
    try:
        data = request.get_json()
        
        if not data or 'message' not in data:
            return jsonify({
                'error': 'Invalid request. Please provide a message in JSON format.',
                'example': {'message': 'Hello, how are you?'}
            }), 400
        
        user_message = data['message']
        
        if not user_message or not user_message.strip():
            return jsonify({
                'error': 'Message cannot be empty.'
            }), 400
        
        # Get enhanced response from chatbot
        bot_response = chatbot.find_best_response(user_message)
        
        response_data = {
            'user_message': bot_response['original_message'],
            'bot_response': bot_response['response'],
            'intent_detected': bot_response['intent'],
            'confidence': bot_response['confidence'],
            'timestamp': __import__('datetime').datetime.now().isoformat()
        }
        
        # Add spell correction info if applicable
        if bot_response['spelling_corrected']:
            response_data['spelling_correction'] = {
                'corrected': True,
                'original': bot_response['original_message'],
                'corrected_text': bot_response['corrected_message']
            }
        
        # Add matched pattern if available
        if bot_response['matched_pattern']:
            response_data['matched_pattern'] = bot_response['matched_pattern']
        
        # Add suggestions for fallback responses
        if 'suggestions' in bot_response:
            response_data['suggestions'] = bot_response['suggestions']
        
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"Error processing chat request: {e}")
        return jsonify({
            'error': 'An error occurred while processing your request.',
            'details': str(e)
        }), 500

@app.route('/test-spelling', methods=['POST'])
def test_spelling():
    """Test spell correction functionality"""
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({
                'error': 'Please provide text to check spelling.',
                'example': {'text': 'Helo wrld, how ar yu?'}
            }), 400
        
        original_text = data['text']
        corrected_text = chatbot.correct_spelling(original_text)
        
        return jsonify({
            'original': original_text,
            'corrected': corrected_text,
            'corrections_made': original_text != corrected_text,
            'timestamp': __import__('datetime').datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            'error': 'An error occurred while checking spelling.',
            'details': str(e)
        }), 500

@app.route('/intents', methods=['GET'])
def get_intents():
    """Get all available intents"""
    intent_list = []
    for intent in chatbot.intents_data.get('intents', []):
        intent_list.append({
            'tag': intent.get('tag', ''),
            'sample_patterns': intent.get('patterns', [])[:3],
            'sample_responses': intent.get('responses', [])[:2]
        })
    
    return jsonify({
        'total_intents': len(intent_list),
        'intents': intent_list,
        'features': {
            'spell_correction': True,
            'fuzzy_matching': True,
            'nlp_preprocessing': True
        }
    })

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'intents_loaded': len(chatbot.intents_data.get('intents', [])),
        'features': {
            'spell_correction': True,
            'nlp_processing': True,
            'fuzzy_matching': True
        },
        'timestamp': __import__('datetime').datetime.now().isoformat()
    })

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'error': 'Endpoint not found',
        'available_endpoints': ['/chat', '/intents', '/health', '/test-spelling', '/']
    }), 404

@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({
        'error': 'Method not allowed',
        'note': 'Make sure you are using the correct HTTP method (GET/POST)'
    }), 405

if __name__ == '__main__':
    print("🤖 Enhanced Chatbot server starting...")
    print("✨ Features: Spell correction, NLP, Fuzzy matching")
    print(f"📊 Loaded {len(chatbot.intents_data.get('intents', []))} intents from intents.json")
    print("🌐 Server will be available at: http://localhost:5001")
    print("💬 Chat endpoint: http://localhost:5001/chat")
    print("🔤 Spell test: http://localhost:5001/test-spelling")
    print("📋 Intents endpoint: http://localhost:5001/intents")
    print("❤️  Health check: http://localhost:5001/health")
    app.run(debug=True, host='0.0.0.0', port=5001)
