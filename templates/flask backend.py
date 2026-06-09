from flask import Flask, render_template, request, redirect
import boto3
import pymysql
import datetime

app = Flask(__name__)

# S3 CONFIG
s3 = boto3.client('s3')
BUCKET_NAME = "library-public-files-12345"

# RDS CONFIG
db = pymysql.connect(
    host="librarydb.c6fki6qmehm4.us-east-1.rds.amazonaws.com",
    user="admin",
    password="StrongPassword123",
    database="librarydb"
)

cursor = db.cursor()

@app.route('/')
def index():
    cursor.execute("SELECT * FROM materials")
    files = cursor.fetchall()
    return render_template("index.html", files=files)

@app.route('/upload', methods=['GET','POST'])
def upload():
    if request.method == 'POST':

        file = request.files['file']
        title = request.form['title']
        description = request.form['description']
        category = request.form['category']

        filename = file.filename

        # Upload to S3
        s3.upload_fileobj(file, BUCKET_NAME, filename)

        file_url = f"https://{BUCKET_NAME}.s3.amazonaws.com/{filename}"

        # Save to RDS
        sql = """
        INSERT INTO materials (title, description, category, filename, s3_url, upload_date)
        VALUES (%s,%s,%s,%s,%s,%s)
        """

        cursor.execute(sql, (
            title, description, category,
            filename, file_url,
            datetime.datetime.now()
        ))

        db.commit()

        return redirect('/')

    return render_template("upload.html")

app.run(host='0.0.0.0', port=5000)
