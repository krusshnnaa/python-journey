from flask import Flask, render_template, redirect, url_for, request
from flask_bootstrap import Bootstrap5
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Float
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired
import requests

API_KEY="8b5eb1ca94ca85c35db8f117c52f6257"
URL="https://api.themoviedb.org/3/search/movie"
INFO_URL="https://api.themoviedb.org/3/movie"
IMG_BASE_URL = "https://image.tmdb.org/t/p/w500"

headers = {
    "accept": "application/json"
}

class AddForm(FlaskForm):
    title = StringField(label="Title")
    submit = SubmitField(label="Add Movie")

class EditForm(FlaskForm):
    rating = StringField(label="Rating")
    review=StringField(label="Review")
    submit=SubmitField(label="Post")

app = Flask(__name__)
app.config['SECRET_KEY'] = '8BYkEfBA6O6donzWlSihBXox7C0sKR6b'
Bootstrap5(app)

class Base(DeclarativeBase):
    pass

app.config['SQLALCHEMY_DATABASE_URI']='sqlite:///movies.db'
db=SQLAlchemy(model_class=Base)
db.init_app(app)

class Movi(db.Model):
    id=db.Column(db.Integer,primary_key=True)
    title=db.Column(db.String(250), unique=True,nullable=False)
    year=db.Column(db.Integer, nullable=False)
    description=db.Column(db.String(500), nullable=False)
    rating=db.Column(db.Float,nullable=False)
    ranking=db.Column(db.Integer,nullable=False)
    review=db.Column(db.String(250),nullable=False)
    img_url=db.Column(db.String(250),nullable=False)
with app.app_context():
    db.create_all()


@app.route("/")
def home():
    result = db.session.execute(db.select(Movi).order_by(Movi.rating))
    all_movies = result.scalars().all()
    for i in range(len(all_movies)):
        all_movies[i].ranking=len(all_movies)-i
    db.session.commit()
    return render_template("index.html",movies=all_movies)

@app.route("/add",methods=["GET","POST"])
def add_title():
    title_form=AddForm()
    if title_form.validate_on_submit():
        save_title=title_form.title.data
        response=requests.get(URL,params={"api_key":API_KEY,"query": save_title},headers=headers)
        data=response.json()["results"]
        return render_template("select.html",options=data)

    return render_template("add.html",form=title_form)


@app.route("/edit", methods=["GET", "POST"])
def edit_page():
    form = EditForm()
    movie_id = request.args.get("id")
    movie_selected = db.get_or_404(Movi, movie_id)
    if form.validate_on_submit():
        movie_selected.rating=float(form.rating.data)
        movie_selected.review=form.review.data
        db.session.commit()
        return redirect(url_for('home'))
    return render_template("edit.html", form=form, movie=movie_selected)

@app.route("/d")
def delt():
    del_id=request.args.get("id")
    del_movi=db.get_or_404(Movi,del_id)
    db.session.delete(del_movi)
    db.session.commit()
    return redirect(url_for("home"))

@app.route("/find")
def find_movie():
    movie_api = request.args.get("id")
    if movie_api:
        movi_url=f"{INFO_URL}/{movie_api}"
        response=requests.get(movi_url,params={"api_key":API_KEY,"language": "en-US"},headers=headers)
        data=response.json()
        new_movi=Movi(
            title=data["title"],
            year=data["release_date"].split("-")[0],
            img_url=f"{IMG_BASE_URL}{data['poster_path']}",
            description=data["overview"],
            rating = 0.0,
            ranking = 0,
            review = "",

        )
        db.session.add(new_movi)
        db.session.commit()
        return redirect(url_for("edit_page",id=new_movi.id))



if __name__ == '__main__':
    app.run(debug=True)
