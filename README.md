# User Profile Card Generator

A form (name, bio, image URL) whose data is sent as JSON to a Flask backend. The server validates it and returns JSON, and the page builds a styled profile card from that response.

## Features
- `POST /profile` accepts `{"name": "...", "bio": "...", "image_url": "https://..."}`
- Server-side validation:
  - name, bio and image URL are required
  - name max 50 characters, bio max 200 characters
  - image URL must start with `https://`
- Invalid input returns **HTTP 400** with `{"error": "message", "field": "name"}`
- The card is built from the server response
- User text is inserted with `textContent`, so a bio like `<b>hi</b>` is shown exactly as typed
- Clear error messages, highlighted field, live bio counter, fallback avatar if the image fails to load
- Card themes (classic, ocean, sunset, forest) - only whitelisted values are accepted by the server
- Stricter image URL check (valid host, no embedded username/password)
- Simple per-client rate limiting on `POST /profile` (HTTP 429)
- Recent cards list (saved in the browser; click one to refill the form), Copy JSON button, dark mode
- Security headers and a request size limit
- Unit tests for validation, themes and rate limiting

## Setup
```bash
git clone <your-repo-url>
cd profile-card-generator
python -m venv venv
# Windows: venv\Scripts\activate
source venv/bin/activate
pip install -r requirements.txt
```

## Run
```bash
python app.py
```
Open http://127.0.0.1:5000 in your browser.

## Run the tests
```bash
python -m unittest discover tests
```

## Try the API
```bash
# valid -> 200
curl -X POST http://127.0.0.1:5000/profile -H "Content-Type: application/json" \
  -d '{"name":"Usha","bio":"Student","image_url":"https://example.com/a.jpg","theme":"ocean"}'

# invalid (http instead of https) -> 400
curl -X POST http://127.0.0.1:5000/profile -H "Content-Type: application/json" \
  -d '{"name":"Usha","bio":"Student","image_url":"http://example.com/a.jpg"}'
```

## Screenshots
### Valid submission
![Valid submission](Screenshot_2026_1208_144816.jpg)

### Invalid submission
![Invalid submission](Screenshot_2026_1208_144855.jpg)

## Project structure
```
app.py              Flask app factory, routes, validation
requirements.txt
templates/
  base.html         shared layout
  home.html         form + preview
static/
  style.css
  app.js            fetch() call and card building
tests/
  test_app.py
```
