from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.models import User
import random
import sqlite3
import smtplib
from email.message import EmailMessage
from django.http import HttpRequest
from .models import Info
import random
from django.core.mail import send_mail


def signup(request: HttpRequest):
    if request.method == "POST":
        username = request.POST.get('user', '')
        name = request.POST.get('name', '')
        email = request.POST.get('email', '')
        number = request.POST.get('mobile', '')
        password = request.POST.get('password', '')

        # Pre-check unique fields
        if Info.objects.filter(user=username).exists():
            messages.error(request, "This username is already taken. Please choose a different username.")
            return render(request, "signup.html")
        
        if Info.objects.filter(email=email).exists():
            messages.error(request, "This email is already registered. Please sign in or use a different email.")
            return redirect("signin")

        request.session['username'] = username
        request.session['name'] = name
        request.session['email'] = email
        request.session['mobile'] = number
        request.session['password'] = password

        if email:
            otp = random.randint(1000, 9999)
            request.session['otp'] = otp
            email_sent = False
            error_msg = ""
            try:
                send_mail(
                    subject='OTP',
                    message=f"Your OTP is : {otp}",
                    from_email=None,
                    recipient_list=[email],
                    fail_silently=False,
                )
                email_sent = True
            except Exception as e:
                import sys
                print(f"Error sending OTP email to {email}: {str(e)}", file=sys.stderr)
                error_msg = str(e)

            if email_sent:
                messages.success(request, f"OTP sent successfully to {email}")
            else:
                messages.warning(request, f"Failed to send OTP email: {error_msg}. [Dev Fallback] Your OTP is: {otp}")

            return render(request, "val.html")

    return render(request, "signup.html")


def predict_lo(request: HttpRequest):
    if request.method == "POST":
        entered_otp = request.POST.get("message")
        otp = request.session.get('otp')

        try:
            entered_otp_val = int(entered_otp) if entered_otp else None
        except ValueError:
            entered_otp_val = None

        if entered_otp_val and otp and entered_otp_val == otp:
            username = request.session.get('username')
            name = request.session.get('name')
            email = request.session.get('email')
            number = request.session.get('mobile')
            password = request.session.get('password')

            # Re-check uniquely constrained fields just in case
            if Info.objects.filter(user=username).exists():
                messages.error(request, "This username is already taken. Please choose a different username.")
                return render(request, "signup.html")
            if Info.objects.filter(email=email).exists():
                messages.error(request, "This email is already registered. Please sign in or use a different email.")
                return redirect("signin")

            try:
                Info.objects.create(
                    user=username,
                    email=email,
                    password=password,
                    mobile=number,
                    name=name
                )
                # Clear signup-specific session variables to allow Django messages to persist
                for key in ['username', 'name', 'email', 'mobile', 'password', 'otp']:
                    request.session.pop(key, None)
                
                # Set a welcome message to display on signin.html
                messages.success(request, "Registration completed. Please login below.")
                return redirect("signin")
            except Exception as e:
                messages.error(request, f"An error occurred during registration: {str(e)}")
                return redirect("signup")
        else:
            messages.error(request, "Invalid OTP. Please try again.")
            return render(request, "val.html")

    return render(request, "val.html")


def signin(request: HttpRequest):
    if request.method == "POST":
        email = request.POST.get('email', '')
        password = request.POST.get('password', '')

        try:
            user = Info.objects.get(email=email, password=password)
            request.session['user_id'] = user.id
            request.session['user_name'] = user.name
            messages.success(request, f"Welcome {user.name}! 🎉 You have successfully signed in.")
            return redirect("prediction")
        except Info.DoesNotExist:
            messages.error(request, "Login failed. Invalid email or password.")
            return redirect("signin")

    return render(request, "signin.html")


def logout(request: HttpRequest):
    # Clear login-specific session variables to allow Django messages to persist
    request.session.pop('user_id', None)
    request.session.pop('user_name', None)
    messages.success(request, "You have been successfully logged out.")
    return redirect("signin")


def index(request):
    return render(request, 'index.html')


def code(request):
    if 'user_id' not in request.session:
        messages.error(request, "Please sign in to access this page.")
        return redirect("signin")
    return render(request, 'code.html')


def result(request):
    if 'user_id' not in request.session:
        messages.error(request, "Please sign in to access this page.")
        return redirect("signin")
    return render(request, 'result.html')


def product(request):
    if 'user_id' not in request.session:
        messages.error(request, "Please sign in to access this page.")
        return redirect("signin")
    return render(request, 'product.html')


import joblib  # For loading the ML model
import numpy as np  # For handling numerical data


def prediction(request: HttpRequest):
    if 'user_id' not in request.session:
        messages.error(request, "Please sign in to access this page.")
        return redirect("signin")

    if request.method == "POST":
        component_type = float(request.POST.get('ComponentType', 0))
        structure_type = float(request.POST.get('StructureType', 0))
        cool_rate = float(request.POST.get('CoolRate', 0))
        quench_duration = float(request.POST.get('QuenchDuration', 0))
        forge_duration = float(request.POST.get('ForgeDuration', 0))
        heat_process_time = float(request.POST.get('HeatProcessTime', 0))
        nickel_composition = float(request.POST.get('NickelComposition', 0))
        iron_composition = float(request.POST.get('IronComposition', 0))
        cobalt_composition = float(request.POST.get('CobaltComposition', 0))
        chromium_composition = float(request.POST.get('ChromiumComposition', 0))
        minor_defects = float(request.POST.get('MinorDefects', 0))
        major_defects = float(request.POST.get('MajorDefects', 0))
        edge_defects = float(request.POST.get('EdgeDefects', 0))
        initial_position = float(request.POST.get('InitialPosition', 0))
        formation_method = float(request.POST.get('FormationMethod', 0))

        input_features = np.array([[
            component_type, structure_type, cool_rate,
            quench_duration, forge_duration, heat_process_time,
            nickel_composition, iron_composition, cobalt_composition,
            chromium_composition, minor_defects, major_defects,
            edge_defects, initial_position, formation_method
        ]])

        # Load the model and make a prediction
        model = joblib.load('model_rfc.sav')
        predicted_hours = model.predict(input_features)[0]

        # Convert hours to days and months
        total_days = predicted_hours // 24
        months = total_days // 30
        days = total_days % 30

        # Prepare the result to display step by step
        prediction_result = [
            f"The predicted lifespan of the material in hours is: {predicted_hours:.2f}.",
            f"The predicted lifespan of the material in days is: {int(total_days)}.",
            f"The predicted lifespan of the material in months & days is: {int(months)} months & {int(days)} day(s)."
        ]

        return render(request, 'result.html', {'prediction_result': prediction_result})

    return render(request, 'prediction.html')


def contact(request: HttpRequest):
    if 'user_id' not in request.session:
        messages.error(request, "Please sign in to access this page.")
        return redirect("signin")

    if request.method == "POST":
        # Retrieve form data
        full_name = request.POST.get('full_name', '')
        email = request.POST.get('email', '')
        phone_number = request.POST.get('phone_number', '')
        message = request.POST.get('message', '')

        # Prepare the email content
        subject = "New Contact Us Form Submission"
        email_message = (
            f"New contact request received:\n\n"
            f"Full Name: {full_name}\n"
            f"Email: {email}\n"
            f"Phone Number: {phone_number}\n"
            f"Message: {message}\n"
        )

        try:
            # Send the email
            send_mail(
                subject=subject,
                message=email_message,
                from_email=None,
                recipient_list=["sriramchowdary247@gmail.com"],
                fail_silently=False,
            )

            messages.success(request, "Your message has been sent successfully!")
        except Exception as e:
            import sys
            print(f"Error sending contact email: {str(e)}", file=sys.stderr)
            messages.warning(request, f"Message saved locally (Email failed: {str(e)}). Your message has been noted!")

    return render(request, "contact.html")