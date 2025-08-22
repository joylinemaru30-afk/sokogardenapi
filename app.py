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







#run the web app
app.run(debug=True)

