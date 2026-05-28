import os
from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'dev-secret-change-me')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tutors.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Models
class Item(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    subject = db.Column(db.String(100), nullable=False)
    hourly_rate = db.Column(db.Integer, nullable=False)
    location = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    availability = db.Column(db.String(200), nullable=False)
    contact_info = db.Column(db.String(200), nullable=True)
    posted_by = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_sold = db.Column(db.Boolean, default=False)

class Interest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey('item.id'), nullable=False)
    interested_by = db.Column(db.String(100), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

with app.app_context():
    db.create_all()

# Seed data (optional, for demo)
@app.before_first_request
def seed_data():
    if Item.query.count() == 0:
        sample_items = [
            Item(title="Calculus I Tutoring", subject="Mathematics", hourly_rate=25, location="Main Library", description="Experienced tutor for Calc I, II, III. Available evenings.", availability="Mon-Fri 6-9pm", posted_by="Alice", contact_info="alice@university.edu"),
            Item(title="Spanish Conversation Practice", subject="Languages", hourly_rate=15, location="Student Union", description="Native speaker offering conversational practice.", availability="Weekends 10am-2pm", posted_by="Carlos", contact_info="carlos@university.edu"),
            Item(title="Intro to Python", subject="Computer Science", hourly_rate=30, location="CS Building", description="Help with assignments and projects. First session free.", availability="Tue/Thu 3-5pm", posted_by="Bob", contact_info="bob@university.edu")
        ]
        db.session.add_all(sample_items)
        db.session.commit()

@app.route('/')
def index():
    query = request.args.get('q', '')
    subject_filter = request.args.get('subject', '')
    items = Item.query.filter_by(is_sold=False)
    if query:
        items = items.filter(Item.title.contains(query) | Item.subject.contains(query) | Item.description.contains(query))
    if subject_filter:
        items = items.filter_by(subject=subject_filter)
    items = items.order_by(Item.created_at.desc()).all()
    subjects = db.session.query(Item.subject).distinct().all()
    subjects = [s[0] for s in subjects]
    return render_template('index.html', items=items, subjects=subjects, query=query, subject_filter=subject_filter)

@app.route('/post', methods=['GET', 'POST'])
def post_item():
    if request.method == 'POST':
        title = request.form['title']
        subject = request.form['subject']
        hourly_rate = int(request.form['hourly_rate'])
        location = request.form['location']
        description = request.form['description']
        availability = request.form['availability']
        contact_info = request.form.get('contact_info', '')
        posted_by = request.form['posted_by']
        new_item = Item(
            title=title, subject=subject, hourly_rate=hourly_rate,
            location=location, description=description,
            availability=availability, contact_info=contact_info,
            posted_by=posted_by
        )
        db.session.add(new_item)
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('index.html')  # form is on index page, so redirect to index

@app.route('/items/<int:item_id>')
def item_detail(item_id):
    item = Item.query.get_or_404(item_id)
    interests = Interest.query.filter_by(item_id=item_id).order_by(Interest.timestamp.desc()).all()
    return render_template('item_detail.html', item=item, interests=interests)

@app.route('/items/<int:item_id>/interest', methods=['POST'])
def express_interest(item_id):
    item = Item.query.get_or_404(item_id)
    name = request.form.get('name', '').strip()
    if not name:
        return redirect(url_for('item_detail', item_id=item_id))
    interest = Interest(item_id=item_id, interested_by=name)
    db.session.add(interest)
    db.session.commit()
    return redirect(url_for('item_detail', item_id=item_id))

@app.route('/items/<int:item_id>/sold', methods=['POST'])
def mark_sold(item_id):
    item = Item.query.get_or_404(item_id)
    item.is_sold = True
    db.session.commit()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)
# hmm
