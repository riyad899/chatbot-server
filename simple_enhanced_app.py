from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import random
import re
import string
from difflib import SequenceMatcher
import logging

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SimpleChatbot:
    def __init__(self):
        self.intents_data = self.load_intents()
        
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

    def simple_spell_correction(self, text):
        """Simple spell correction using basic patterns"""
        corrections = {
            # Common misspellings
            'helo': 'hello', 'helllo': 'hello', 'hllo': 'hello',
            'how r u': 'how are you', 'how r yu': 'how are you',
            'wat': 'what', 'wut': 'what', 'whut': 'what',
            'prodcts': 'products', 'prodct': 'product',
            'shipng': 'shipping', 'shiping': 'shipping',
            'paymnt': 'payment', 'paymet': 'payment',
            'metods': 'methods', 'metod': 'method',
            'opshuns': 'options', 'opshun': 'option',
            'thx': 'thanks', 'thanx': 'thanks', 'ty': 'thank you',
            'u': 'you', 'ur': 'your', 'vry': 'very', 'mch': 'much',
            'gudby': 'goodbye', 'gudbye': 'goodbye', 'bye': 'goodbye',
            'hlp': 'help', 'halp': 'help', 'hepl': 'help',
            'suport': 'support', 'suport': 'support',
            'custmer': 'customer', 'costomer': 'customer',
            'servce': 'service', 'servis': 'service',
            'acont': 'account', 'acount': 'account',
            'ordr': 'order', 'oder': 'order',
            'retrun': 'return', 'retern': 'return',
            'pric': 'price', 'prce': 'price',
            'discont': 'discount', 'disount': 'discount',
            'availabl': 'available', 'avaliable': 'available',
            'troubl': 'trouble', 'truble': 'trouble',
            'problm': 'problem', 'probem': 'problem'
        }
        
        # Apply corrections
        words = text.lower().split()
        corrected_words = []
        
        for word in words:
            # Remove punctuation for checking
            clean_word = word.strip(string.punctuation)
            
            if clean_word in corrections:
                # Preserve punctuation
                if word.endswith('.'):
                    corrected_words.append(corrections[clean_word] + '.')
                elif word.endswith('?'):
                    corrected_words.append(corrections[clean_word] + '?')
                elif word.endswith('!'):
                    corrected_words.append(corrections[clean_word] + '!')
                else:
                    corrected_words.append(corrections[clean_word])
            else:
                corrected_words.append(word)
        
        return ' '.join(corrected_words)

    def preprocess_text(self, text):
        """Simple text preprocessing"""
        # Convert to lowercase
        text = text.lower()
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Remove common stopwords
        stopwords = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were'}
        words = text.split()
        filtered_words = [word for word in words if word not in stopwords and word.isalpha()]
        
        return ' '.join(filtered_words), words

    def calculate_similarity(self, user_text, pattern):
        """Calculate similarity between user text and pattern"""
        user_processed, user_words = self.preprocess_text(user_text)
        pattern_processed, pattern_words = self.preprocess_text(pattern)
        
        # Word overlap score
        user_set = set(user_words)
        pattern_set = set(pattern_words)
        if pattern_set:
            word_overlap = len(user_set.intersection(pattern_set)) / len(pattern_set)
        else:
            word_overlap = 0
        
        # String similarity
        string_similarity = SequenceMatcher(None, user_processed, pattern_processed).ratio()
        
        # Combined score
        combined_score = (word_overlap * 0.7) + (string_similarity * 0.3)
        
        return combined_score

    def find_best_response(self, user_message):
        """Find the best matching response with basic spell correction"""
        original_message = user_message
        
        # Step 1: Apply simple spell correction
        corrected_message = self.simple_spell_correction(user_message)
        spelling_corrected = corrected_message != user_message
        
        # Step 2: Find best match
        best_match = None
        best_score = 0
        best_pattern = ""
        
        for intent in self.intents_data.get('intents', []):
            for pattern in intent.get('patterns', []):
                score = self.calculate_similarity(corrected_message, pattern)
                
                if score > best_score:
                    best_score = score
                    best_match = intent
                    best_pattern = pattern
        
        # Step 3: Generate response
        if best_match and best_score > 0.3:  # Threshold for good match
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
        """Generate a helpful fallback response"""
        fallback_message = "I'm sorry, I didn't understand that completely."
        
        if spelling_corrected:
            fallback_message += f" I tried to correct some spelling in your message."
        
        fallback_message += " Could you please rephrase your question or try asking about:\n"
        fallback_message += "• Our products and services\n"
        fallback_message += "• Payment and shipping options\n"
        fallback_message += "• Account and order information\n"
        fallback_message += "• Technical support\n"
        fallback_message += "• Returns and refunds"
        
        return {
            'response': fallback_message,
            'intent': 'unknown',
            'confidence': 0.0,
            'matched_pattern': None,
            'spelling_corrected': spelling_corrected,
            'original_message': original_message,
            'corrected_message': corrected_message if spelling_corrected else None
        }

# Initialize the chatbot
chatbot = SimpleChatbot()

@app.route('/')
def home():
    """Home page with API information"""
    return jsonify({
        'message': 'Simple Enhanced Chatbot API with Basic Spell Correction!',
        'features': [
            'Basic spell correction',
            'Fuzzy text matching',
            'Simple preprocessing',
            'Intelligent fallback responses'
        ],
        'endpoints': {
            '/chat': 'POST - Send a message to the chatbot',
            '/intents': 'GET - Get all available intents',
            '/health': 'GET - Check API health',
            '/test-spelling': 'POST - Test basic spell correction'
        },
        'usage': {
            'chat_endpoint': {
                'method': 'POST',
                'url': '/chat',
                'body': {'message': 'your message here (basic spelling mistakes OK!)'},
                'example': 'curl -X POST -H "Content-Type: application/json" -d \'{"message":"Helo, can u help me?"}\' http://localhost:5001/chat'
            }
        }
    })

@app.route('/chat', methods=['POST'])
def chat():
    """Enhanced chat endpoint with basic spell correction"""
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
        
        # Get response from chatbot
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
        
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"Error processing chat request: {e}")
        return jsonify({
            'error': 'An error occurred while processing your request.',
            'details': str(e)
        }), 500

@app.route('/test-spelling', methods=['POST'])
def test_spelling():
    """Test basic spell correction functionality"""
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({
                'error': 'Please provide text to check spelling.',
                'example': {'text': 'Helo wrld, how r u?'}
            }), 400
        
        original_text = data['text']
        corrected_text = chatbot.simple_spell_correction(original_text)
        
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
            'basic_spell_correction': True,
            'fuzzy_matching': True,
            'text_preprocessing': True
        }
    })

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'intents_loaded': len(chatbot.intents_data.get('intents', [])),
        'features': {
            'basic_spell_correction': True,
            'text_processing': True,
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
    print("🤖 Simple Enhanced Chatbot server starting...")
    print("✨ Features: Basic spell correction, Fuzzy matching")
    print(f"📊 Loaded {len(chatbot.intents_data.get('intents', []))} intents from intents.json")
    print("🌐 Server will be available at: http://localhost:5001")
    print("💬 Chat endpoint: http://localhost:5001/chat")
    print("🔤 Spell test: http://localhost:5001/test-spelling")
    print("📋 Intents endpoint: http://localhost:5001/intents")
    print("❤️  Health check: http://localhost:5001/health")
    app.run(debug=True, host='0.0.0.0', port=5001)
