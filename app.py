from flask import Flask, request, jsonify, render_template_string
from PIL import Image
import os
import random

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

stats = {
    "Plastic": 0,
    "Paper": 0,
    "Glass": 0,
    "Metal": 0,
    "Organic": 0,
    "E-Waste": 0
}

HTML = '''
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>AI Smart Waste Management</title>

<style>

*{
margin:0;
padding:0;
box-sizing:border-box;
font-family:Arial;
}

body{
background:linear-gradient(135deg,#0f2027,#203a43,#2c5364);
color:white;
}

header{
padding:25px;
text-align:center;
font-size:35px;
font-weight:bold;
background:#111;
}

.container{
width:90%;
max-width:1100px;
margin:auto;
padding:30px;
}

.card{
background:white;
color:black;
border-radius:15px;
padding:25px;
margin-top:20px;
box-shadow:0 10px 20px rgba(0,0,0,.3);
}

input[type=file]{
padding:12px;
width:100%;
}

button{
padding:15px;
margin-top:20px;
border:none;
background:#00b894;
color:white;
font-size:18px;
cursor:pointer;
border-radius:8px;
}

button:hover{
background:#019875;
}

img{
max-width:350px;
margin-top:20px;
display:none;
border-radius:12px;
}

.result{
font-size:28px;
margin-top:20px;
font-weight:bold;
color:#009432;
}

.dashboard{
display:grid;
grid-template-columns:repeat(auto-fit,minmax(180px,1fr));
gap:15px;
margin-top:30px;
}

.box{
background:#0984e3;
padding:25px;
border-radius:12px;
text-align:center;
font-size:20px;
color:white;
}

footer{
text-align:center;
padding:20px;
margin-top:30px;
background:#111;
}

</style>

</head>

<body>

<header>
♻ AI Smart Waste Management System
</header>

<div class="container">

<div class="card">

<h2>Upload Waste Image</h2>

<input type="file" id="image" accept="image/*">

<img id="preview">

<br>

<button onclick="uploadImage()">Classify Waste</button>

<div class="result" id="result"></div>

</div>

<div class="dashboard">

<div class="box">
Plastic
<h2 id="Plastic">0</h2>
</div>

<div class="box">
Paper
<h2 id="Paper">0</h2>
</div>

<div class="box">
Glass
<h2 id="Glass">0</h2>
</div>

<div class="box">
Metal
<h2 id="Metal">0</h2>
</div>

<div class="box">
Organic
<h2 id="Organic">0</h2>
</div>

<div class="box">
E-Waste
<h2 id="EWaste">0</h2>
</div>

</div>

</div>

<footer>
AI Smart Waste Management System | Flask + HTML + CSS + JavaScript
</footer>

<script>

let img=document.getElementById("image");

img.onchange=function(){

let reader=new FileReader();

reader.onload=function(e){

let p=document.getElementById("preview");

p.src=e.target.result;

p.style.display="block";

}

reader.readAsDataURL(img.files[0]);

}

function uploadImage(){

let file=img.files[0];

if(!file){
alert("Please select an image.");
return;
}

let data=new FormData();

data.append("image",file);

fetch("/predict",{
method:"POST",
body:data
})
.then(r=>r.json())
.then(data=>{

document.getElementById("result").innerHTML="Detected Waste : "+data.class;

document.getElementById("Plastic").innerHTML=data.stats.Plastic;
document.getElementById("Paper").innerHTML=data.stats.Paper;
document.getElementById("Glass").innerHTML=data.stats.Glass;
document.getElementById("Metal").innerHTML=data.stats.Metal;
document.getElementById("Organic").innerHTML=data.stats.Organic;
document.getElementById("EWaste").innerHTML=data.stats["E-Waste"];

});

}

</script>

</body>

</html>
'''

def predict_waste(path):

    img = Image.open(path).convert("RGB")
    img = img.resize((100,100))

    pixels = list(img.getdata())

    r = sum(i[0] for i in pixels)/len(pixels)
    g = sum(i[1] for i in pixels)/len(pixels)
    b = sum(i[2] for i in pixels)/len(pixels)

    brightness = (r+g+b)/3

    if g > r and g > b:
        return "Organic"

    elif brightness > 220:
        return "Paper"

    elif b > r and b > g:
        return "Glass"

    elif r > 180 and g > 170:
        return "Plastic"

    elif brightness < 60:
        return "E-Waste"

    else:
        return random.choice(["Metal","Plastic","Glass"])


@app.route("/")
def home():
    return render_template_string(HTML)


@app.route("/predict", methods=["POST"])
def predict():

    if "image" not in request.files:
        return jsonify({"error":"No image uploaded"})

    file = request.files["image"]

    if file.filename == "":
        return jsonify({"error":"No file selected"})

    path = os.path.join(UPLOAD_FOLDER, file.filename)

    file.save(path)

    waste = predict_waste(path)

    stats[waste] += 1

    return jsonify({
        "class": waste,
        "stats": stats
    })


if __name__ == "__main__":
    app.run(debug=True)