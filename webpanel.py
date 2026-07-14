from flask import Flask, render_template_string, request, redirect
from models import session, Subscription
from config import WEB_PANEL_PASSWORD
import traceback

app = Flask(__name__)

HTML_TEMPLATE = """
<!doctype html>
<html>
<head>
    <title>PricePeeper Admin</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; }
        table { border-collapse: collapse; width: 100%; }
        th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
        th { background-color: #f2f2f2; }
        a { color: red; text-decoration: none; }
        a:hover { text-decoration: underline; }
        .error { color: red; margin-bottom: 20px; }
    </style>
</head>
<body>
    <h1>Subscriptions</h1>
    {% if error %}
        <div class="error">{{ error }}</div>
    {% endif %}
    <table>
        <tr><th>ID</th><th>User ID</th><th>URL</th><th>Current Price</th><th>Delete</th></tr>
        {% for sub in subscriptions %}
        <tr>
            <td>{{ sub.id }}</td>
            <td>{{ sub.user_id }}</td>
            <td>{{ sub.url }}</td>
            <td>{{ sub.current_price }}</td>
            <td><a href="/delete/{{ sub.id }}">Delete</a></td>
        </tr>
        {% endfor %}
    </table>
</body>
</html>
"""

@app.route('/')
def index():
    # Basic Auth check
    auth = request.authorization
    if not auth or auth.password != WEB_PANEL_PASSWORD:
        return ('Unauthorized', 401, {'WWW-Authenticate': 'Basic realm="Login Required"'})

    try:
        subs = session.query(Subscription).all()
        return render_template_string(HTML_TEMPLATE, subscriptions=subs, error=None)
    except Exception as e:
        # Log the full error to console
        print("❌ Error fetching subscriptions:")
        traceback.print_exc()
        # Show a user-friendly message
        return render_template_string(HTML_TEMPLATE, subscriptions=[], error=f"Database error: {str(e)}")

@app.route('/delete/<int:sub_id>')
def delete(sub_id):
    auth = request.authorization
    if not auth or auth.password != WEB_PANEL_PASSWORD:
        return ('Unauthorized', 401, {'WWW-Authenticate': 'Basic realm="Login Required"'})

    try:
        sub = session.query(Subscription).get(sub_id)
        if sub:
            session.delete(sub)
            session.commit()
    except Exception as e:
        print("❌ Error deleting subscription:")
        traceback.print_exc()
    return redirect('/')

if __name__ == '__main__':
    print("✅ Web panel starting at http://localhost:5000")
    app.run(debug=True, port=5000)