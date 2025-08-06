# 🤖 Enhanced Chatbot with Spell Correction & NLP

This project demonstrates how to create a Flask-based chatbot that can understand and respond to user messages even with spelling mistakes. The chatbot uses natural language processing techniques and spell correction to provide intelligent responses.

## 📁 Project Structure

```
chatbot/
├── app.py                      # Basic Flask chatbot server
├── enhanced_app.py             # Advanced version with full NLP (requires more dependencies)
├── simple_enhanced_app.py      # Simplified enhanced version (recommended)
├── intents.json               # Chatbot training data with intents and responses
├── requirements.txt           # Python dependencies
├── test_interface.html        # Basic web interface for testing
├── enhanced_test_interface.html # Enhanced web interface
└── README.md                  # This documentation
```

## 🚀 Quick Start

### Method 1: Simple Enhanced Version (Recommended)

1. **Install basic dependencies**:
   ```bash
   pip install Flask
   ```

2. **Run the simple enhanced server**:
   ```bash
   python simple_enhanced_app.py
   ```

3. **Open the test interface**:
   - Open `enhanced_test_interface.html` in your browser
   - Or visit `http://localhost:5001` in your browser

### Method 2: Full Enhanced Version (More Features)

1. **Install all dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the enhanced server**:
   ```bash
   python enhanced_app.py
   ```

## 🎯 Features Comparison

| Feature | Basic App | Simple Enhanced | Full Enhanced |
|---------|-----------|-----------------|---------------|
| Basic chat responses | ✅ | ✅ | ✅ |
| Intent matching | ✅ | ✅ | ✅ |
| Confidence scoring | ✅ | ✅ | ✅ |
| Basic spell correction | ❌ | ✅ | ✅ |
| Advanced spell correction | ❌ | ❌ | ✅ |
| NLP preprocessing | ❌ | ✅ | ✅ |
| NLTK integration | ❌ | ❌ | ✅ |
| Fuzzy string matching | ❌ | ✅ | ✅ |
| Smart suggestions | ❌ | ✅ | ✅ |

## 🔤 Spell Correction Examples

The chatbot can handle various types of spelling mistakes:

### Basic Corrections
- `helo` → `hello`
- `wat` → `what`
- `u` → `you`
- `ur` → `your`
- `thx` → `thanks`

### Common Misspellings
- `prodcts` → `products`
- `shipng` → `shipping`
- `paymnt` → `payment`
- `how r u` → `how are you`

### Test Examples
Try these messages with spelling mistakes:

```
"Helo, how r u?"
"Wat prodcts do u sel?"
"Shipng opshuns?"
"Paymnt metods?"
"Thx u vry mch"
"Gudby"
```

## 📊 API Endpoints

### 1. Chat Endpoint
**POST** `/chat`

Send a message to the chatbot and get an intelligent response.

**Request**:
```json
{
  "message": "Helo, wat prodcts do u sel?"
}
```

**Response**:
```json
{
  "user_message": "Helo, wat prodcts do u sel?",
  "bot_response": "We offer electronics, clothing, and home goods",
  "intent_detected": "products",
  "confidence": 0.85,
  "spelling_correction": {
    "corrected": true,
    "original": "Helo, wat prodcts do u sel?",
    "corrected_text": "hello, what products do you sell?"
  },
  "matched_pattern": "What products do you sell?",
  "timestamp": "2025-08-07T10:30:00"
}
```

### 2. Test Spelling
**POST** `/test-spelling`

Test the spell correction functionality independently.

**Request**:
```json
{
  "text": "Helo wrld, how r u?"
}
```

**Response**:
```json
{
  "original": "Helo wrld, how r u?",
  "corrected": "hello world, how are you?",
  "corrections_made": true,
  "timestamp": "2025-08-07T10:30:00"
}
```

### 3. Health Check
**GET** `/health`

Check server status and loaded intents.

### 4. List Intents
**GET** `/intents`

Get all available intents and sample patterns.

## 🧠 How It Works

### 1. Spell Correction Process

The chatbot uses a multi-step approach to handle spelling mistakes:

1. **Pattern Matching**: Common misspellings are mapped to correct words
2. **Context Preservation**: Punctuation and capitalization are maintained
3. **Intelligent Replacement**: Only known misspellings are corrected

### 2. Intent Matching Algorithm

1. **Preprocessing**: Remove stopwords, normalize text
2. **Similarity Calculation**: 
   - Word overlap scoring (70% weight)
   - String similarity (30% weight)
3. **Confidence Threshold**: Minimum 30% confidence required
4. **Best Match Selection**: Highest scoring intent wins

### 3. Response Generation

1. **High Confidence** (>40%): Return random response from matched intent
2. **Medium Confidence** (20-40%): Provide suggestions
3. **Low Confidence** (<20%): Fallback with helpful guidance

## 🛠️ Customization

### Adding New Intents

Edit `intents.json` to add new conversation patterns:

```json
{
  "tag": "new_feature",
  "patterns": [
    "Tell me about new features",
    "What's new?",
    "Latest updates"
  ],
  "responses": [
    "Here are our latest features...",
    "We've recently added..."
  ]
}
```

### Adding Spell Corrections

In `simple_enhanced_app.py`, update the `corrections` dictionary:

```python
corrections = {
    'helo': 'hello',
    'your_misspelling': 'correct_spelling',
    # Add more corrections here
}
```

### Adjusting Confidence Thresholds

Modify the scoring thresholds in the `find_best_response` method:

```python
if best_match and best_score > 0.3:  # Lower = more lenient
    # Return matched response
```

## 🌐 Web Interface Features

The enhanced test interface (`enhanced_test_interface.html`) includes:

- **Real-time Chat**: Interactive chat interface
- **Spell Check Testing**: Dedicated spell correction tester
- **Quick Actions**: Pre-made test messages with spelling mistakes
- **Confidence Visualization**: Visual confidence bars
- **Server Status**: Real-time API status monitoring

## 🔧 Troubleshooting

### Common Issues

1. **Server won't start**:
   - Check if Flask is installed: `pip install Flask`
   - Ensure `intents.json` exists in the same directory

2. **Spell correction not working**:
   - Verify the word is in the corrections dictionary
   - Check that preprocessing isn't removing the word

3. **Low confidence scores**:
   - Add more similar patterns to your intents
   - Lower the confidence threshold
   - Improve spell correction coverage

### Performance Tips

1. **For better spell correction**: Add more common misspellings to the dictionary
2. **For better matching**: Add more pattern variations to each intent
3. **For faster responses**: Reduce the number of intents or patterns

## 📈 Advanced Usage

### Integration with Other Services

```python
# Example: Add logging
import logging
logging.basicConfig(level=logging.INFO)

# Example: Add database storage
# Store conversations for analysis

# Example: Add authentication
# Protect admin endpoints
```

### Scaling Considerations

- Use a proper WSGI server (Gunicorn) for production
- Implement caching for better performance
- Consider using a database for large intent datasets
- Add rate limiting to prevent abuse

## 📝 Example Conversations

### Successful Spell Correction
```
User: "Helo, I ned hlp with my ordr"
Bot: "Hello! I can help you with your order. What specific assistance do you need?"
```

### Product Inquiry with Mistakes
```
User: "Wat prodcts do u sel?"
Bot: "We offer electronics, clothing, and home goods"
```

### Payment Question
```
User: "How can I mak paymnt?"
Bot: "We accept Visa, Mastercard, Amex, PayPal and Apple Pay"
```

## 🎓 Learning Resources

This chatbot demonstrates several key concepts:

1. **Natural Language Processing**: Text preprocessing and similarity matching
2. **Spell Correction**: Pattern-based error correction
3. **Intent Recognition**: Mapping user input to predefined categories
4. **Confidence Scoring**: Quantifying match quality
5. **Fallback Handling**: Graceful degradation for unmatched input

## 🤝 Contributing

To improve the chatbot:

1. Add more spelling corrections to handle additional mistakes
2. Expand the intents.json with more conversation patterns
3. Improve the similarity scoring algorithm
4. Add support for more languages
5. Implement machine learning for better intent recognition

## 📜 License

This project is for educational purposes. Feel free to modify and use as needed.

---

**Happy Chatting!** 🤖💬
