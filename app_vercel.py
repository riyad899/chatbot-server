from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import random
import re
import string
from difflib import SequenceMatcher
import os

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Load intents data
def load_intents():
    try:
        # For Vercel deployment, the file will be in the same directory
        file_path = os.path.join(os.path.dirname(__file__), 'intents.json')
        with open(file_path, 'r', encoding='utf-8') as file:
            return json.load(file)
    except FileNotFoundError:
        print("Error: intents.json file not found!")
        return {"intents": []}
    except json.JSONDecodeError:
        print("Error: Invalid JSON format in intents.json!")
        return {"intents": []}

# Load intents at startup
intents_data = load_intents()

def similarity(a, b):
    """Calculate similarity between two strings"""
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()

def correct_spelling(text):
    """Simple spell correction for common mistakes"""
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
        'gudby': 'goodbye', 'gudbye': 'goodbye',
        'hlp': 'help', 'halp': 'help', 'hepl': 'help',
        'suport': 'support', 'custmer': 'customer',
        'servce': 'service', 'servis': 'service',
        'acont': 'account', 'acount': 'account',
        'ordr': 'order', 'oder': 'order',
        'retrun': 'return', 'retern': 'return',
        'pric': 'price', 'prce': 'price',
        'discont': 'discount', 'disount': 'discount',
        'availabl': 'available', 'avaliable': 'available',
        'troubl': 'trouble', 'truble': 'trouble',
        'problm': 'problem', 'probem': 'problem',
        'wel come': 'welcome', 'wellcome': 'welcome',
        'gud': 'good', 'gd': 'good'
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

def find_best_response(user_message):
    """Find the best matching response for user message with spell correction"""
    original_message = user_message
    
    # Step 1: Apply spell correction
    corrected_message = correct_spelling(user_message)
    spelling_corrected = corrected_message != user_message
    
    # Step 2: Find best match using corrected message
    user_message = corrected_message.lower().strip()
    best_match = None
    best_score = 0
    
    for intent in intents_data.get('intents', []):
        for pattern in intent.get('patterns', []):
            # Check for exact word matches
            pattern_words = set(pattern.lower().split())
            message_words = set(user_message.split())
            
            # Calculate word overlap score
            common_words = pattern_words.intersection(message_words)
            word_score = len(common_words) / len(pattern_words) if pattern_words else 0
            
            # Calculate string similarity
            string_score = similarity(user_message, pattern.lower())
            
            # Combined score (giving more weight to word matches)
            combined_score = (word_score * 0.7) + (string_score * 0.3)
            
            if combined_score > best_score and combined_score > 0.3:  # Minimum threshold
                best_score = combined_score
                best_match = intent
    
    if best_match:
        responses = best_match.get('responses', [])
        if responses:
            response_data = {
                'response': random.choice(responses),
                'intent': best_match.get('tag', 'unknown'),
                'confidence': round(best_score, 2),
                'original_message': original_message,
                'spelling_corrected': spelling_corrected
            }
            
            # Add corrected message if spelling was corrected
            if spelling_corrected:
                response_data['corrected_message'] = corrected_message
            
            return response_data
    
    # Default response if no good match found
    fallback_message = "I'm sorry, I didn't understand that."
    if spelling_corrected:
        fallback_message += f" I tried to correct the spelling in your message."
    fallback_message += " Could you please rephrase your question?"
    
    return {
        'response': fallback_message,
        'intent': 'unknown',
        'confidence': 0.0,
        'original_message': original_message,
        'spelling_corrected': spelling_corrected,
        'corrected_message': corrected_message if spelling_corrected else None
    }

@app.route('/')
def home():
    """Home page with API information"""
    return jsonify({
        'message': 'Enhanced Chatbot API with Spell Correction is running on Vercel! 🚀',
        'features': [
            'Automatic spell correction',
            'Smart intent matching',
            'Confidence scoring',
            'Cross-origin support',
            'Deployed on Vercel'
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
                'example': 'Try: "Helo, how r u?" or "Wat prodcts do u sel?"'
            }
        },
        'deployment': {
            'platform': 'Vercel',
            'status': 'Live',
            'intents_loaded': len(intents_data.get('intents', []))
        }
    })

@app.route('/chat', methods=['POST'])
def chat():
    """Main chat endpoint"""
    try:
        # Get JSON data from request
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
        bot_response = find_best_response(user_message)
        
        return jsonify({
            'user_message': bot_response['original_message'],
            'bot_response': bot_response['response'],
            'intent_detected': bot_response['intent'],
            'confidence': bot_response['confidence'],
            'spelling_correction': {
                'applied': bot_response['spelling_corrected'],
                'original': bot_response['original_message'],
                'corrected': bot_response.get('corrected_message', bot_response['original_message'])
            } if bot_response['spelling_corrected'] else None,
            'deployment': 'Vercel',
            'timestamp': __import__('datetime').datetime.now().isoformat()
        })
        
    except Exception as e:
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
                'example': {'text': 'Helo wrld, how r u?'}
            }), 400
        
        original_text = data['text']
        corrected_text = correct_spelling(original_text)
        
        return jsonify({
            'original': original_text,
            'corrected': corrected_text,
            'corrections_made': original_text != corrected_text,
            'deployment': 'Vercel',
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
    for intent in intents_data.get('intents', []):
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
            'confidence_scoring': True
        },
        'deployment': 'Vercel'
    })

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'intents_loaded': len(intents_data.get('intents', [])),
        'features': {
            'spell_correction': True,
            'cors_enabled': True,
            'fuzzy_matching': True
        },
        'deployment': {
            'platform': 'Vercel',
            'status': 'Live'
        },
        'timestamp': __import__('datetime').datetime.now().isoformat()
    })

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'error': 'Endpoint not found',
        'available_endpoints': ['/chat', '/intents', '/health', '/test-spelling', '/'],
        'deployment': 'Vercel'
    }), 404

@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({
        'error': 'Method not allowed',
        'note': 'Make sure you are using the correct HTTP method (GET/POST)',
        'deployment': 'Vercel'
    }), 405

# For Vercel, we need to export the app
if __name__ == '__main__':
    app.run(debug=True)

# Vercel entry point
def handler(request):
    return app(request)
