# Chatbot Flask Server

A simple Flask server that provides a REST API for a chatbot using JSON data for responses.

## Features

- 🤖 **Smart Intent Matching**: Uses word overlap and string similarity algorithms to find the best matching response
- 📊 **Multiple Endpoints**: Chat, intents listing, and health check endpoints
- 🎯 **Confidence Scoring**: Returns confidence level for each response
- 🔄 **Random Responses**: Multiple responses per intent for variety
- 📝 **Comprehensive Logging**: Detailed request/response information
- ⚡ **Fast Response**: Lightweight and efficient matching algorithm

## Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Server**:
   ```bash
   python app.py
   ```

3. **Server will start on**: `http://localhost:5000`

## API Endpoints

### 1. Chat Endpoint
**POST** `/chat`

Send a message to the chatbot and get a response.

**Request Body**:
```json
{
  "message": "Hello, how are you?"
}
```

**Response**:
```json
{
  "user_message": "Hello, how are you?",
  "bot_response": "Hello! How can I help you today?",
  "intent_detected": "greeting",
  "confidence": 0.85,
  "timestamp": "2025-08-07T10:30:00"
}
```

**Example using curl**:
```bash
curl -X POST -H "Content-Type: application/json" -d '{"message":"Hello"}' http://localhost:5000/chat
```

### 2. Intents Endpoint
**GET** `/intents`

Get list of all available intents with sample patterns and responses.

**Response**:
```json
{
  "total_intents": 45,
  "intents": [
    {
      "tag": "greeting",
      "sample_patterns": ["Hi there", "Hello!", "Hey"],
      "sample_responses": ["Hello! How can I help you today?", "Hi there! What can I do for you?"]
    }
  ]
}
```

### 3. Health Check
**GET** `/health`

Check if the API is running and how many intents are loaded.

**Response**:
```json
{
  "status": "healthy",
  "intents_loaded": 45,
  "timestamp": "2025-08-07T10:30:00"
}
```

### 4. Home Page
**GET** `/`

Get API information and usage examples.

## Usage Examples

### Using Python requests:
```python
import requests

# Send a message to the chatbot
response = requests.post('http://localhost:5000/chat', 
                        json={'message': 'What products do you sell?'})
print(response.json())
```

### Using JavaScript fetch:
```javascript
fetch('http://localhost:5000/chat', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    message: 'I need help with my order'
  })
})
.then(response => response.json())
.then(data => console.log(data));
```

### Using PowerShell:
```powershell
$body = @{
    message = "Hello there"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:5000/chat" -Method POST -Body $body -ContentType "application/json"
```

## How It Works

1. **Intent Matching**: The chatbot analyzes your message using:
   - Word overlap scoring (70% weight)
   - String similarity scoring (30% weight)
   - Minimum confidence threshold of 0.3

2. **Response Selection**: Once an intent is matched, a random response is selected from the available responses for that intent.

3. **Fallback**: If no good match is found, a default "didn't understand" message is returned.

## File Structure

```
chatbot/
├── app.py              # Main Flask application
├── intents.json        # Chatbot training data
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## Customization

### Adding New Intents

Edit `intents.json` to add new intents:

```json
{
  "tag": "new_intent",
  "patterns": [
    "pattern 1",
    "pattern 2"
  ],
  "responses": [
    "response 1",
    "response 2"
  ]
}
```

### Modifying Matching Algorithm

Edit the `find_best_response()` function in `app.py` to adjust:
- Confidence thresholds
- Scoring weights
- Matching algorithms

## Error Handling

The API includes comprehensive error handling:
- Invalid JSON format
- Missing message field
- Empty messages
- Server errors
- Invalid endpoints
- Wrong HTTP methods

## Development

To run in development mode with auto-reload:
```bash
python app.py
```

The server runs with `debug=True` by default, so changes to the code will automatically reload the server.

## Production Deployment

For production deployment, consider:
1. Using a production WSGI server like Gunicorn
2. Setting up environment variables
3. Implementing authentication if needed
4. Adding rate limiting
5. Setting up logging

Example Gunicorn deployment:
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```
