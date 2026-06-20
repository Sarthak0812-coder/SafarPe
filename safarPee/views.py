from django.shortcuts import render,HttpResponse,redirect
from django.db import DatabaseError, connection, IntegrityError
import logging
from django.http import JsonResponse
from django.core.mail import send_mail
from django.contrib import messages
from safarPe.settings import EMAIL_HOST_USER
from .models import OTP , Tourist
from datetime import datetime
import random
import math
from django.db import transaction
from datetime import datetime


logger = logging.getLogger(__name__)
# Create your views here.
def index(request):

    return render(request, "index.html", {"username": request.session.get('username')})

def login(request):
    try:
        if(request.method == 'POST'):
            print("login function")
            email=request.POST.get('Email',"safarpe@gmail.com")
            password = request.POST.get('Password',"")
            temp = 1

            print("login ka email pasword",email,password)
            # cpass = request.POST.get('CPassword',"")
            with connection.cursor() as cursor:
                cursor.execute("SELECT * FROM tourist")
                columns = [col[0] for col in cursor.description]  # Get column names
                rows = cursor.fetchall()
                users = [dict(zip(columns, row)) for row in rows]  # Convert to dictionary
                print(users)
                for user in users:
                    if(email == user['email'] and password == user['password']):
                        print("Hurray")
                        request.session["userid"]=user['userid']
                        request.session['username'] = user['name']
                        request.session['email'] = email
                        request.session['is_logged_in'] = True  # Custom session flag
                        temp=0
                        break
                    else:
                        temp=1
                if temp==0:
                        send_otp(email)
                else:
                    messages.error(request, "Email or Password  mismatch!!!")
                    return redirect("login")
    


    except:
        print("Error")
        
        
   
    return render(request,'login.html')

def logout(request):
    if (request.method=="POST"):
        request.session.flush()
        return render(request, "index.html")


def signup(request):
    error_message = "" 
    try:    
        if (request.method == 'POST'):
            print("Inside POST request",request.method)
            
            # username = email = password = upi = phone = "" 
            username = request.POST.get('username', "")
            email = request.POST.get('email', "")
            password = request.POST.get('password', "")
            upi = request.POST.get('upi', "")
            phone = request.POST.get('phone', "")

            print("Received Data:", username, email, password, upi, phone)  # Debugging Print

            with connection.cursor() as cursor:
                    cursor.execute(
                        "SELECT * FROM tourist WHERE email = %s", [email]
                    )
                    result = cursor.fetchall()

            if(result):
                raise IntegrityError("Email already exists. Please use a different email.")

            else:
                if(username!="" and email!="" and password!="" and upi!="" and phone!=""):

                    with connection.cursor() as cursor:
                        cursor.execute(
                            "INSERT INTO tourist (name, email, password, upiid, contact) VALUES (%s, %s, %s, %s, %s)", (username, email, password, upi, phone)
                        )
                    connection.commit()  # Ensure transaction is committed
                            
                    print("Data inserted successfully!")  # Should print if code reaches here



                    # # **Create Session After Signup**
                    # request.session['username'] = username
                    # request.session['email'] = email
                    # request.session['is_logged_in'] = True  # Custom session flag

                    return redirect('login')  # Redirect to dashboard after signup
                else:
                    print("Please fill the details")

    except IntegrityError as e:
        error_message = str(e)  # Capture database-related error
    except ValueError as e:
        error_message = str(e)  # Capture validation error
    except Exception as e:
        print("Signup error:", e)
        error_message = "Something went wrong! Please try again later."


    return render(request,'signup.html', {"error_message": error_message})


def modal1(request):
    if request.method == 'POST':
        try:
            id = request.POST.get("exampleInput1", "")
            userid = request.session.get('userid')

            if not userid:
                messages.error(request, "User not logged in.")
                return redirect("index")

            request.session["grpid"] = id

            with connection.cursor() as cursor:
                cursor.execute("SELECT * FROM GRP WHERE GRPID = %s", [id])
                columns = [col[0] for col in cursor.description]
                rows = cursor.fetchall()
                group = [dict(zip(columns, row)) for row in rows]

                if not group:
                    messages.error(request, "Incorrect GRP ID!!")
                    return redirect("index")

                for user in group:
                    if user["userid"] == userid:
                        messages.warning(request, "User already exists, View the group!!!")
                        return redirect("index")

                # If user not in group, insert into GRP
                cursor.execute("INSERT INTO grp (grpid, grpname, userid) VALUES (%s, %s, %s)", 
                               (id, group[0]["grpname"], userid))
                connection.commit()

                return redirect("plantrip")

        except IntegrityError as e:
            messages.error(request, f"Database Error: {str(e)}")
        except Exception as e:
            messages.error(request, f"Something went wrong: {str(e)}")

    return redirect("index")

def modal2(request):
    print("modal2", request.method)

    if request.method == 'POST':
        try:
            name = request.POST.get('grp_name', '')  # Corrected input name
            print("name", type(name))
            grpid=(name[0:3]+str(random.randint(1000, 9999)))
            print("name", type(grpid))
            request.session["grpid"]=grpid
            userid = request.session.get('userid')  # Get user ID from session

            if not userid:
                return render(request, "index.html", {"error_message": "User not logged in"})  # Updated key to match template

            if name.strip():  # Ensuring name is not empty
                with connection.cursor() as cursor:
                    cursor.execute("INSERT INTO grp (grpid,grpname, userid,admin) VALUES (%s ,%s, %s,%s)", (grpid,name, userid,1))
                    connection.commit()  # Commit transaction

                return redirect('plantrip')  # Redirect after success

        except Exception as e:
            return render(request, "index.html", {"error_message": f"Error: {str(e)}"})  # Updated error key

    return redirect('index')  # Redirect if accessed without POST



def send_otp(request_or_email):
    email = request_or_email.POST.get("Email") if hasattr(request_or_email, "POST") else request_or_email
    if not email:
        return JsonResponse({"error": "Email is required"}, status=400)
    
    print("send_otp", email)
    # email = request.POST.get('Email',"safarpe@gmail.com")
    # Create or update OTP
    otp_instance, created = OTP.objects.get_or_create(email=email)
    otp_instance.save()

    # Send OTP via email
    try:
        send_mail(
            "Your OTP Code",
            f"Your OTP code is {otp_instance.otp}",
            EMAIL_HOST_USER,  # Sender email
            [email],  # Receiver email
            fail_silently=False,
        )
    except Exception as e:
        logger.warning("OTP email could not be sent: %s", e)

    if hasattr(request_or_email, "POST"):
        return JsonResponse({"message": "OTP generated"})

 

    # return render("login.html")

def verify_otp(request):

    print("request + verify_otp",request.method)
   
    if (request.method == "POST"):
        email = request.POST.get("email")
        otp_entered = request.POST.get("otp")
        print("otp_entered",otp_entered)
        try:
            otp_instance = OTP.objects.get(email=email)
            print(otp_instance.otp)
            
            # Check if OTP is valid
            # and otp_instance.is_valid()
            if otp_instance.otp == otp_entered :
                # Log in the user (assuming they exist)
                user = Tourist.objects.filter(email=email).first()
                print("user details ",user)
                if user:
                    
                    return redirect("index")
                else:
                    return JsonResponse({"error": "User not found"}, status=400)
            else:
                messages.error(request, "Incorrect OTP")
                return redirect("login")

        except OTP.DoesNotExist:
            return JsonResponse({"error": "OTP not found"}, status=400)

    return render(request, "login.html")



def viewgrp(request):
    if request.method == 'POST':
        try:
            group_id = request.POST.get('gid')
            print("view grp grp id ",group_id)
            request.session['grpid'] = group_id
            print(request.session['grpid'])
            return redirect('plantrip')
        
            # return redirect('plantrip') 
        except Exception as e:
            print("error",e)
    return render(request, 'index.html')
def plantrip(request):
    try:
        print("Request method received:", request.method)
        admin = None
        
        if request.method == 'POST':
            print("Entered plan a trip")
            grp = request.POST.get('gid')
            request.session['grpid'] = grp
            

        else:
            grp = request.session.get('grpid')  # Retrieve from session
            print(grp)
        userid = request.session.get("userid")
        if not grp:
            messages.error(request, "Group ID missing.")
            return redirect("index")

        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM grp g INNER JOIN tourist t on t.userid = g.userid WHERE grpid = %s",[grp])

            # cursor.execute("SELECT * FROM grp WHERE grpid=%s", [grp])
            columns = [col[0] for col in cursor.description]  
            rows = cursor.fetchall()
            users = [dict(zip(columns, row)) for row in rows]
            print("users",users)
            for i in users:
                if i["admin"] == 1:  # Corrected attribute access
                    admin = i["userid"]
            print (admin)
        with connection.cursor() as cursor:
                cursor.execute("SELECT * FROM grp WHERE userid = %s AND grpid = %s", [userid, grp])
                columns = [col[0] for col in cursor.description]
                rows = cursor.fetchall()
                balance = [dict(zip(columns, row)) for row in rows]
                print("sarthak",balance)
        
        
        return render(request, "plantrip.html", {"users": users, "admin": admin,"balance": balance})
                    
    except Exception as e:
        print("Error:", e)
        return render(request, "index.html", {"message": "An error occurred."}) 


def add(request):
    try:
        if request.method == 'POST':
            #selected_ids=[]
            selected_ids = request.POST.getlist('userids')
            amount_str = request.POST.get('amount')
            description = request.POST.get('area')
            grp = request.session.get('grpid')
            print("desc",description)
            print("sarthak",selected_ids)
            
            user_id = request.session.get("userid")
            
            
            if not selected_ids:
                return HttpResponse("No users selected.", status=400)

            
            amount = float(amount_str)
            
            num_selected = len(selected_ids)
            print("len",selected_ids)
            avg = amount / num_selected

            
            with connection.cursor() as cursor:
                    # Update the current user's balance
                    cursor.execute(
                        "UPDATE grp SET balance = balance - %s, indiexp = indiexp + %s, totalexp = totalexp + %s WHERE grpid=%s AND userid=%s",
                        ((num_selected - 1) * avg, avg, amount, grp, user_id)
                    )

                    # Update the balances of the selected users
                    for selected_id in selected_ids:
                        if selected_id != user_id:
                            cursor.execute(
                                "UPDATE grp SET balance = balance + %s, indiexp = indiexp + %s, totalexp = totalexp + %s WHERE grpid=%s AND userid=%s",
                                (avg, avg, amount,grp,selected_id)
                            )
            now = datetime.now()  # Gives current date and timeSELE
            print(now)
            names = []

            for i in selected_ids:
                with connection.cursor() as cursor:
                    cursor.execute("SELECT name FROM TOURIST WHERE userid = (%s)", (i,))  # fixed here
                    result = cursor.fetchone()
                    print("Result:", result) 
                    if result:
                        names.append(result[0])

            print("names list:", names)

            names_str = ", ".join(names)  # no loop needed
            print("names string:", names_str)

            with connection.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO amt_desc (description, time, userid, amount, grpid, names) VALUES (%s, %s, %s, %s, %s, %s)",
                    (description, now, user_id, amount_str, grp, names_str)
                )

            messages.success(request, f"₹{amount} Amount added!!!")
            return redirect("plantrip")

        return HttpResponse("Invalid request.", status=400)

    except Exception as e:
        print("Error:", e)
        return HttpResponse(f"An error occurredttttttt: {e}", status=500)






def make_payment(request):
    
    try:
        userid = request.session.get('userid')
        grp = request.session.get('grpid')
        print("grp",grp)
        with connection.cursor() as cursor:
            cursor.execute("SELECT balance, userid FROM grp WHERE balance > 0 AND  grpid=%s ORDER BY balance ASC" ,[grp])
            columns = [col[0] for col in cursor.description]  
            rows = cursor.fetchall()
            payers = [dict(zip(columns, row)) for row in rows]
            print(payers)  

        with connection.cursor() as cursor1:
            cursor1.execute("SELECT balance, userid FROM grp WHERE balance < 0 AND grpid=%s ORDER BY balance ASC",[grp])
            columns1 = [col[0] for col in cursor1.description]  
            rows1 = cursor1.fetchall()
            receivers = [dict(zip(columns1, row)) for row in rows1]  
            print(receivers)

        transactions = []
        payer_index, receiver_index = 0, 0

        while payer_index < len(payers) and receiver_index < len(receivers):
            payer = payers[payer_index]
            receiver = receivers[receiver_index]

            amount = min(payer["balance"], abs(receiver["balance"]))

            transactions.append({
               "from": payer["userid"],
               "to": receiver["userid"],
               "amount": amount
            })

            payer["balance"] -= amount
            receiver["balance"] += amount  

            if payer["balance"] == 0:
                payer_index += 1
            if receiver["balance"] == 0:
                receiver_index += 1

        with connection.cursor() as cursor:
            for t in transactions:
                cursor.execute(
                    "INSERT INTO payment(fromUserId, toUserId, amount,grpid) VALUES (%s, %s, %s,%s)",
                    [t['from'], t['to'], t['amount'],grp]
                )

                print(f"User {t['from']} pays User {t['to']} an amount of {t['amount']}")
        messages.success(request, "Settle up was successful!")
        return redirect("plantrip")
    except DatabaseError as e:
        print("DB Error:", e)
        messages.error(request, "Something went wrong while settling up.")
    
    
    

        # Fetch all users

def dopay(request):
    try:
        if request.method == "POST":
            with connection.cursor() as cursor:
                cursor.execute("DELETE FROM payment")  

                return redirect("make_payment")  

    except Exception as e:
        print("Error in dopay:", str(e))  
    return redirect("plantrip")


def transaction(request):
    try:
        if request.method == "POST":
            user_id = request.session.get('userid')
            grp= request.session.get('grpid')
            if not user_id:
                return JsonResponse({"error": "User not logged in"}, status=400)

            with connection.cursor() as cursor:
                cursor.execute("SELECT * FROM payment WHERE fromUserId=%s AND grpid=%s" , [user_id,grp])
                columns = [col[0] for col in cursor.description]  
                rows = cursor.fetchall()
                pay = [dict(zip(columns, row)) for row in rows]
               
            with connection.cursor() as cursor:
                cursor.execute("SELECT wallet FROM tourist WHERE userid = %s", [user_id])
                result = cursor.fetchone()
                wallet = result[0] if result else 0
                print("wallet",wallet)
            with connection.cursor() as cursor:
                cursor.execute("DELETE FROM payment")
            return render(request, "plantrip.html", {"pay": pay,"wallet":wallet})

        

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

def gettrans(request):
    try:
        user_id = request.session.get('userid')
        grp= request.session.get('grpid')
        print("grp",grp)
        if not user_id:
            return JsonResponse({"error": "User not logged in"}, status=400)

        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM payment WHERE toUserId=%s AND grpid=%s", [user_id, grp])
            columns = [col[0] for col in cursor.description]
            rows = cursor.fetchall()
            get = [dict(zip(columns, row)) for row in rows]
            print("GET",get)
            
        with connection.cursor() as cursor:
                cursor.execute("SELECT wallet FROM tourist WHERE userid = %s", [user_id])
                result = cursor.fetchone()
                wallet = result[0] if result else 0
                print("wallet",wallet)
        with connection.cursor() as cursor:
                cursor.execute("DELETE FROM payment")

        return render(request, "plantrip.html", {"get": get,"wallet":wallet})

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

def payto(request):
    try:
        if request.method == "POST":
            fromid = request.POST.get("fromUserId")
            toid = request.POST.get("toUserId")
            amount = request.POST.get("amount")

            if not all([fromid, toid, amount]):
                return JsonResponse({"error": "Missing data in request"}, status=400)

            
            with connection.cursor() as cursor:
                    cursor.execute(
                        "UPDATE grp SET balance = balance - %s WHERE userid = %s",
                        [amount, fromid]
                    ) 
                    cursor.execute(
                        "UPDATE grp SET balance = balance + %s WHERE userid = %s",
                        [amount, toid]
                    )   
                    cursor.execute(
                        "DELETE FROM payment WHERE fromUserId = %s AND toUserId = %s",
                        [fromid, toid]
                    )
                    cursor.execute(
                        "UPDATE tourist SET wallet = wallet + %s WHERE userid = %s",
                        [amount, toid]
                    )
                    cursor.execute(
                        "UPDATE tourist SET wallet = wallet - %s WHERE userid = %s",
                        [amount, fromid]
                    )
            print("done")
            messages.success(request, "Payment Successfull!!")
            return redirect("plantrip")  

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
    

def about(request):
        return render(request, "about.html")


def allgrp(request):

    try:
        user_id = request.session.get('userid')
        with connection.cursor() as cursor:
            cursor.execute("SELECT grpid FROM grp WHERE userid = %s", [user_id])
            columns = [col[0] for col in cursor.description]
            rows = cursor.fetchall()
            allgrp = [dict(zip(columns, row)) for row in rows]

            return render(request, "viewgrp.html", {"allgrp":allgrp})
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

def description(request):
    try:
        grp_id = request.session.get('grpid')
        print(grp_id)
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM amt_desc WHERE grpid = %s", [grp_id])
            columns = [col[0] for col in cursor.description]
            rows = cursor.fetchall()
            description = [dict(zip(columns, row)) for row in rows]
            print("desc",description)
            return render(request, "description.html", {"description":description})
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
    
def converter(request):
    try:
        return render(request, "converter.html")
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
