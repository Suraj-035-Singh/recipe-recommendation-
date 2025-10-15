from flask import Flask, render_template, request, redirect, url_for, session, flash
import csv
import bcrypt
import os
import requests

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Replace with your actual YouTube API key
YOUTUBE_API_KEY = 'AIzaSyAIquFuLQT76HlvaVkjriVnv7tUtyNxG_I'

# Sample users dictionary to simulate a user database
users = {}

# Load recipes from CSV into a list of dictionaries
def load_recipes():
    recipes = []
    with open('recipes.csv', 'r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            recipes.append(row)
    return recipes

recipes = load_recipes()

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

        users[email] = {'username': username, 'password': hashed_password}
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = users.get(email)
        if user and bcrypt.checkpw(password.encode('utf-8'), user['password']):
            session['user'] = email
            flash('Login successful!', 'success')
            return redirect(url_for('search'))
        else:
            flash('Invalid credentials, please try again.', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))
@app.route('/search', methods=['POST', 'GET'])
def search():
    if request.method == 'POST':
        ingredient = request.form.get('ingredient')
        recipes = []
        with open('recipes.csv', 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                if ingredient.lower() in row['ingredients'].lower():
                    recipes.append({
                        'title': row['title'],
                        'ingredients': row['ingredients'],
                        'instructions': row['instructions'],
                        'cuisine': row['cuisine'],
                        'dietary_restrictions': row['dietary_restrictions']
                    })
        print(f"Search Query: {ingredient}")
        print(f"Matching Recipes: {recipes}")
        return render_template('search_results.html', recipes=recipes)
    return render_template('search.html')


@app.route('/recipe/<int:recipe_id>')
def recipe_details(recipe_id):
    recipe = next((r for r in recipes if int(r['id']) == recipe_id), None)
    if not recipe:
        flash('Recipe not found.', 'danger')
        return redirect(url_for('search'))

    youtube_videos = get_youtube_videos(recipe['title'])
    return render_template('recipe_details.html', recipe=recipe, youtube_videos=youtube_videos)

def get_youtube_videos(query):
    url = f'https://www.googleapis.com/youtube/v3/search?part=snippet&maxResults=5&q={query}&key={YOUTUBE_API_KEY}'
    response = requests.get(url)
    if response.status_code == 200:
        return response.json().get('items', [])
    return []

if __name__ == '__main__':
    app.run(debug=True)
