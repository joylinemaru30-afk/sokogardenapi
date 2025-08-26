from flask import *
#import pymysql library that will enable you to create a connection between vscode and thw db(sql) 
import pymysql
import pymysql.cursors
#create a web app
app = Flask (__name__)

#configure the upload folder(where the files will be stored)
app.config['UPLOAD_FOLDER']='static/images'
import os

#below is a singup route(registration)
@app.route("/api/signup",methods=["POST"])
def signup():
    if request .method=="POST":
       # extract different details entered on the phone
       username=request.form["username"]
       password=request.form["password"]
       email=request.form["email"]
       phone=request.form["phone"]

       #print("the inserted details are:",(username,password,email,phone))
       #create/establish a connection to the database
       connection=pymysql.connect(host="localhost",user="root",password="",database="sokogarden")

       #create a cursor
       cursor=connection.cursor()

       #structer an sql query to insert data into a table 
       sql="INSERT INTO `users`( `user_name`, `password`, `email`, `phone`) VALUES (%s,%s,%s,%s)"

       #put the data into a tuple
       data=(username, password,email,phone)

       #use the data to execute the sql as you reaplace the placeholders with the actual data
       cursor.execute(sql,data)

       #commit the changes into the database
       connection.commit()
       return jsonify({"message":"user registered successfully"})





@app.route("/api/signin",methods=["POST"])
def signin():
    if request .method=="POST":
        email=request.form["email"]
        password=request.form["password"]

        #print ("the inserted email and password are:", (email,password))

        #create a connection to the db
        connection=pymysql.connect(host="localhost",user="root",password="",
        database="sokogarden")

        #create a cursor
        cursor=connection.cursor(pymysql.cursors.DictCursor)

        #structure an sql for loging in
        sql="SELECT * FROM `users` WHERE email =%s AND password=%s"

        #create a tupple for the data
        data=(email,password)

        #use the cursor to execute the sql as you replace the placeholders with the actual data
        cursor.execute(sql,data)

        #check whether there is a user being returned based on the inserted emailand password
        #if there is a user the numbr of rows are more than one 
        #if there is no user the number of rows are zero

        if cursor.rowcount==0:
            return jsonify({"message":"login failed.Please try again"})
        else:
            #when the details are correct create a variable called user and store the details of the user and return a succes message
            user=cursor.fetchone()


            return jsonify({"message":"login succesful","user":user})     




@app.route("/api/addproduct",methods=["POST"])
def addproduct():
    if request.method=="POST":
        #Extract details fromthe keys on the form and store them into variables
        product_name=request.form["product_name"]
        product_description=request.form["product_description"]
        product_cost=request.form["product_cost"]

        #the product photo we shall request from the file
        product_photo=request.files["product_photo"]
        #extract the file name of the photo    
        filename=product_photo.filename
        #by use of the os (operating system library)take the path of the photo
        photo_path= os.path.join(app.config['UPLOAD_FOLDER'],filename)
        #save your photo on that particular path
        product_photo.save(photo_path)

        #print("The product details are:",(product_name,product_description,product_cost,photo_path))

        
        sql="INSERT INTO `product_details`( `product_name`, `product_description`, `product_cost`, `product_photo`) VALUES (%s,%s,%s,%s)"
        data=(product_name, product_description,product_cost,filename)

        connection=pymysql.connect(host="localhost",user="root",password="",
         database="sokogarden")

        #create a cursor
        cursor=connection.cursor(pymysql.cursors.DictCursor)
        cursor.execute(sql,data)

       #commit the changes into the database
        connection.commit()
        
    
        
        
        return jsonify ({"message":" product added succesful"})


@app.route("/api/getproducts",methods=["GET"])
def getproducts():
    #establish connection to the db
    connection=pymysql.connect(host="localhost",user="root",password="",database="sokogarden")
    #create a cursor
    cursor = connection.cursor(pymysql.cursors.DictCursor)
    #structure the sql to fetch all records
    sql="select* from product_details"
    #use cursor to execute the sql
    cursor.execute(sql)
    #create variable that will hold all the products fetched from the db
   
    products=cursor.fetchall()
    #then return the products as the response
    
    return jsonify(products)



    return jsonify({"message":"get products route accessed"})


# Mpesa Payment Route
import requests
import datetime
import base64
from requests.auth import HTTPBasicAuth

@app.route('/api/mpesa_payment', methods=['POST'])
def mpesa_payment():
    if request.method == 'POST':
        # Extract POST Values sent
        amount = request.form['amount']
        phone = request.form['phone']

        # Provide consumer_key and consumer_secret provided by safaricom
        # pass keys
        consumer_key = "GTWADFxIpUfDoNikNGqq1C3023evM6UH"
        consumer_secret = "amFbAoUByPV2rM5A"

        # Authenticate Yourself using above credentials to Safaricom Services, and Bearer Token this is used by safaricom for security identification purposes - Your are given Access
        api_URL = "https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials"  # AUTH URL
        # Provide your consumer_key and consumer_secret
        response = requests.get(api_URL, auth=HTTPBasicAuth(consumer_key, consumer_secret))
        # Get response as Dictionary
        data = response.json()
        # Retrieve the Provide Token
        # Token allows you to proceed with the transaction
        access_token = "Bearer" + ' ' + data['access_token']

        #  GETTING THE PASSWORD
        timestamp = datetime.datetime.today().strftime('%Y%m%d%H%M%S')  # Current Time
        passkey = 'bfb279f9aa9bdbcf158e97dd71a467cd2e0c893059b10f78e6b72ada1ed2c919'  # Passkey(Safaricom Provided)
        business_short_code = "174379"  # Test Paybile (Safaricom Provided)
        # Combine above 3 Strings to get data variable
        data = business_short_code + passkey + timestamp
        # Encode to Base64
        encoded = base64.b64encode(data.encode())
        password = encoded.decode()

        # BODY OR PAYLOAD
        payload = {
            "BusinessShortCode": "174379",
            "Password":password,
            "Timestamp": timestamp,
            "TransactionType": "CustomerPayBi/llOnline",
            "Amount": "1",  # use 1 when testing
            "PartyA": phone,  # change to your number
            "PartyB": "174379",
            "PhoneNumber": phone,
            "CallBackURL": "https://coding.co.ke/api/confirm.php",
            "AccountReference": "SokoGarden Online",
            "TransactionDesc": "Payments for Products"
        }

        # POPULAING THE HTTP HEADER, PROVIDE THE TOKEN ISSUED EARLIER
        headers = {
            "Authorization": access_token,
            "Content-Type": "application/json"
        }

        # Specify STK Push  Trigger URL
        url = "https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest"  
        # Create a POST Request to above url, providing headers, payload
        # Below triggers an STK Push to the phone number indicated in the payload and the amount.
        response = requests.post(url, json=payload, headers=headers)
        print(response.text) #
        # Give a Response
        return jsonify({"message": "An MPESA Prompt has been sent to Your Phone, Please Check & Complete Payment"})







#run the web app
app.run(debug=True)

