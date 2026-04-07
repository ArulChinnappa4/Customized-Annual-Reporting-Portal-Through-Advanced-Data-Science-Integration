# import json
# import requests
# from django.contrib import messages
# from django.contrib.auth import authenticate, login, logout
# from django.http import HttpResponse, JsonResponse
# from django.shortcuts import get_object_or_404, redirect, render, reverse
# from django.views.decorators.csrf import csrf_exempt

# from .EmailBackend import EmailBackend
# from .models import Attendance, Session, Subject
# from .models import Event

# # Create your views here.


# def login_page(request):
#     if request.user.is_authenticated:
#         if request.user.user_type == '1':
#             return redirect(reverse("admin_home"))
#         elif request.user.user_type == '2':
#             return redirect(reverse("staff_home"))
#         else:
#             return redirect(reverse("student_home"))
#     return render(request, 'main_app/login.html')


# def doLogin(request, **kwargs):
#     if request.method != 'POST':
#         return HttpResponse("<h4>Denied</h4>")
#     else:
#         #Google recaptcha
#         captcha_token = request.POST.get('g-recaptcha-response')
#         captcha_url = "https://www.google.com/recaptcha/api/siteverify"
#         captcha_key = "6LfswtgZAAAAABX9gbLqe-d97qE2g1JP8oUYritJ"
#         data = {
#             'secret': captcha_key,
#             'response': captcha_token
#         }
#         # Make request
#         try:
#             captcha_server = requests.post(url=captcha_url, data=data)
#             response = json.loads(captcha_server.text)
#             if response['success'] == False:
#                 messages.error(request, 'Invalid Captcha. Try Again')
#                 return redirect('/')
#         except:
#             messages.error(request, 'Captcha could not be verified. Try Again')
#             return redirect('/')
        
#         #Authenticate
#         user = EmailBackend.authenticate(request, username=request.POST.get('email'), password=request.POST.get('password'))
#         if user != None:
#             login(request, user)
#             if user.user_type == '1':
#                 return redirect(reverse("admin_home"))
#             elif user.user_type == '2':
#                 return redirect(reverse("staff_home"))
#             else:
#                 return redirect(reverse("student_home"))
#         else:
#             messages.error(request, "Invalid details")
#             return redirect("/")



# def logout_user(request):
#     if request.user != None:
#         logout(request)
#     return redirect("/")

# def events_json(request):
#     events = Event.objects.all()
#     data = []
#     for event in events:
#         data.append({
#             "title": event.title,
#             "start": str(event.start),
#             "end": str(event.end) if event.end else None,
#         })
#     return JsonResponse(data, safe=False)

# @csrf_exempt
# def add_event(request):
#     if request.method == "POST":
#         data = json.loads(request.body)
#         title = data.get("title")
#         start = data.get("start")
#         end = data.get("end", None)
#         Event.objects.create(title=title, start=start, end=end)
#         return JsonResponse({"status": "success"})
#     return JsonResponse({"status": "fail"}, status=400)


# @csrf_exempt
# def get_attendance(request):
#     subject_id = request.POST.get('subject')
#     session_id = request.POST.get('session')
#     try:
#         subject = get_object_or_404(Subject, id=subject_id)
#         session = get_object_or_404(Session, id=session_id)
#         attendance = Attendance.objects.filter(subject=subject, session=session)
#         attendance_list = []
#         for attd in attendance:
#             data = {
#                     "id": attd.id,
#                     "attendance_date": str(attd.date),
#                     "session": attd.session.id
#                     }
#             attendance_list.append(data)
#         return JsonResponse(json.dumps(attendance_list), safe=False)
#     except Exception as e:
#         return None


# def showFirebaseJS(request):
#     data = """
#     // Give the service worker access to Firebase Messaging.
# // Note that you can only use Firebase Messaging here, other Firebase libraries
# // are not available in the service worker.
# importScripts('https://www.gstatic.com/firebasejs/7.22.1/firebase-app.js');
# importScripts('https://www.gstatic.com/firebasejs/7.22.1/firebase-messaging.js');

# // Initialize the Firebase app in the service worker by passing in
# // your app's Firebase config object.
# // https://firebase.google.com/docs/web/setup#config-object
# firebase.initializeApp({
#     apiKey: "AIzaSyBarDWWHTfTMSrtc5Lj3Cdw5dEvjAkFwtM",
#     authDomain: "sms-with-django.firebaseapp.com",
#     databaseURL: "https://sms-with-django.firebaseio.com",
#     projectId: "sms-with-django",
#     storageBucket: "sms-with-django.appspot.com",
#     messagingSenderId: "945324593139",
#     appId: "1:945324593139:web:03fa99a8854bbd38420c86",
#     measurementId: "G-2F2RXTL9GT"
# });

# // Retrieve an instance of Firebase Messaging so that it can handle background
# // messages.
# const messaging = firebase.messaging();
# messaging.setBackgroundMessageHandler(function (payload) {
#     const notification = JSON.parse(payload);
#     const notificationOption = {
#         body: notification.body,
#         icon: notification.icon
#     }
#     return self.registration.showNotification(payload.notification.title, notificationOption);
# });
#     """
#     return HttpResponse(data, content_type='application/javascript')

# import json
# import re
# from datetime import datetime
# from django.http import JsonResponse
# from django.shortcuts import render
# from django.views.decorators.csrf import csrf_exempt
# from django.views.decorators.http import require_POST
# from PyPDF2 import PdfReader

# from .models import Event, AcademicCalendarFile


# # --- Dashboard ---
# def dashboard(request):
#     context = {
#         "page_title": "Dashboard",
#         "total_students": 0,
#         "total_staff": 0,
#         "total_course": 0,
#         "total_subject": 0,
#         "subject_list": json.dumps([]),
#         "attendance_list": json.dumps([]),
#     }
#     return render(request, "main_app/dashboard.html", context)


# # --- JSON list of events for FullCalendar ---
# def events_json(request):
#     qs = Event.objects.all()
#     events = [
#         {
#             "id": e.id,
#             "title": e.title,
#             "start": e.start.strftime("%Y-%m-%d"),
#             "end": e.end.strftime("%Y-%m-%d") if e.end else None,
#         }
#         for e in qs
#     ]
#     return JsonResponse(events, safe=False)


# # --- Add single event ---
# @csrf_exempt
# def add_event(request):
#     if request.method == "POST":
#         try:
#             data = json.loads(request.body)
#             title = data.get("title")
#             start = data.get("start")
#             end = data.get("end")

#             if not title or not start:
#                 return JsonResponse({"status": "fail", "message": "Title and start required"}, status=400)

#             start_dt = datetime.strptime(start, "%Y-%m-%d").date()
#             end_dt = datetime.strptime(end, "%Y-%m-%d").date() if end else None

#             Event.objects.create(title=title, start=start_dt, end=end_dt)
#             return JsonResponse({"status": "success"})
#         except Exception as ex:
#             return JsonResponse({"status": "fail", "message": str(ex)}, status=400)
#     return JsonResponse({"status": "fail", "message": "Invalid method"}, status=400)


# # --- Upload academic calendar PDF and parse events ---
# @require_POST
# def upload_academic_calendar(request):
#     year = request.POST.get("year")
#     sem_name = request.POST.get("sem_name")
#     sem_start = request.POST.get("sem_start")
#     sem_end = request.POST.get("sem_end")
#     uploaded_file = request.FILES.get("file")

#     if not (year and sem_name and sem_start and sem_end and uploaded_file):
#         return JsonResponse({"status": "fail", "message": "Missing fields"}, status=400)

#     try:
#         sem_start_dt = datetime.strptime(sem_start, "%Y-%m-%d").date()
#         sem_end_dt = datetime.strptime(sem_end, "%Y-%m-%d").date()
#     except ValueError:
#         return JsonResponse({"status": "fail", "message": "Invalid date format"}, status=400)

#     ac_file = AcademicCalendarFile.objects.create(
#         year=int(year),
#         sem_name=sem_name,
#         sem_start=sem_start_dt,
#         sem_end=sem_end_dt,
#         uploaded_file=uploaded_file,
#     )

#     created_count = 0
#     parse_log = []

#     try:
#         reader = PdfReader(ac_file.uploaded_file.path)
#         text = []
#         for page in reader.pages:
#             text.append(page.extract_text() or "")

#         full_text = "\n".join(text)

#         # Date patterns
#         date_patterns = [
#             r"\d{4}-\d{2}-\d{2}",     # 2025-09-15
#             r"\d{2}/\d{2}/\d{4}",     # 15/09/2025
#             r"\d{2}-\d{2}-\d{4}",     # 15-09-2025
#             r"\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4}",  # 15 Sep 2025
#         ]
#         date_regex = re.compile("|".join(date_patterns))

#         for line in full_text.splitlines():
#             line = line.strip()
#             if not line:
#                 continue

#             m = date_regex.search(line)
#             if not m:
#                 continue

#             date_str = m.group(0)
#             parsed_date = None
#             for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d %b %Y", "%d %B %Y"):
#                 try:
#                     parsed_date = datetime.strptime(date_str, fmt).date()
#                     break
#                 except Exception:
#                     continue

#             if not parsed_date:
#                 parse_log.append(f"Could not parse date: {date_str}")
#                 continue

#             if not (sem_start_dt <= parsed_date <= sem_end_dt):
#                 parse_log.append(f"Out of range: {parsed_date} ({line})")
#                 continue

#             title = date_regex.sub("", line).strip(" -:|,")
#             if not title:
#                 title = f"Academic Activity ({parsed_date.isoformat()})"

#             exists = Event.objects.filter(title=title, start=parsed_date).exists()
#             if not exists:
#                 Event.objects.create(title=title, start=parsed_date)
#                 created_count += 1
#                 parse_log.append(f"Created: {parsed_date} -> {title}")
#             else:
#                 parse_log.append(f"Skipped duplicate: {parsed_date} -> {title}")

#         ac_file.parsed = True
#         ac_file.save()

#     except Exception as ex:
#         return JsonResponse({"status": "fail", "message": f"Parse error: {str(ex)}"}, status=500)

#     return JsonResponse({"status": "success", "created": created_count, "log": "\n".join(parse_log)})
import json
import re
import requests
from datetime import datetime

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render, reverse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from PyPDF2 import PdfReader

from .EmailBackend import EmailBackend
from .models import Attendance, Session, Subject, Event, AcademicCalendarFile
from .models import StudentResult, Student, Subject


# ---------------- AUTH ----------------
def login_page(request):
    if request.user.is_authenticated:
        if request.user.user_type == '1':
            return redirect(reverse("admin_home"))
        elif request.user.user_type == '2':
            return redirect(reverse("staff_home"))
        else:
            return redirect(reverse("student_home"))
    return render(request, 'main_app/login.html')


def doLogin(request, **kwargs):
    if request.method != 'POST':
        return HttpResponse("<h4>Denied</h4>")

    # Google reCAPTCHA
    captcha_token = request.POST.get('g-recaptcha-response')
    captcha_url = "https://www.google.com/recaptcha/api/siteverify"
    captcha_key = "6LfswtgZAAAAABX9gbLqe-d97qE2g1JP8oUYritJ"
    data = {'secret': captcha_key, 'response': captcha_token}

    try:
        captcha_server = requests.post(url=captcha_url, data=data)
        response = json.loads(captcha_server.text)
        if response.get('success') is False:
            messages.error(request, 'Invalid Captcha. Try Again')
            return redirect('/')
    except Exception:
        messages.error(request, 'Captcha could not be verified. Try Again')
        return redirect('/')

    # Authenticate via EmailBackend
    user = EmailBackend.authenticate(
        request,
        username=request.POST.get('email'),
        password=request.POST.get('password')
    )
    if user:
        login(request, user)
        if user.user_type == '1':
            return redirect(reverse("admin_home"))
        elif user.user_type == '2':
            return redirect(reverse("staff_home"))
        else:
            return redirect(reverse("student_home"))
    else:
        messages.error(request, "Invalid details")
        return redirect("/")


def logout_user(request):
    if request.user:
        logout(request)
    return redirect("/")


# ---------------- FIREBASE SERVICE WORKER ----------------
def showFirebaseJS(request):
    # returns firebase service worker JS (used by your template to fetch notifications)
    data = """
// Give the service worker access to Firebase Messaging.
// Note that you can only use Firebase Messaging here, other Firebase libraries
// are not available in the service worker.
importScripts('https://www.gstatic.com/firebasejs/7.22.1/firebase-app.js');
importScripts('https://www.gstatic.com/firebasejs/7.22.1/firebase-messaging.js');

// Initialize the Firebase app in the service worker by passing in
// your app's Firebase config object.
// https://firebase.google.com/docs/web/setup#config-object
firebase.initializeApp({
    apiKey: "AIzaSyBarDWWHTfTMSrtc5Lj3Cdw5dEvjAkFwtM",
    authDomain: "sms-with-django.firebaseapp.com",
    databaseURL: "https://sms-with-django.firebaseio.com",
    projectId: "sms-with-django",
    storageBucket: "sms-with-django.appspot.com",
    messagingSenderId: "945324593139",
    appId: "1:945324593139:web:03fa99a8854bbd38420c86",
    measurementId: "G-2F2RXTL9GT"
});

// Retrieve an instance of Firebase Messaging so that it can handle background
// messages.
const messaging = firebase.messaging();
messaging.setBackgroundMessageHandler(function (payload) {
    const notification = JSON.parse(payload);
    const notificationOption = {
        body: notification.body,
        icon: notification.icon
    }
    return self.registration.showNotification(payload.notification.title, notificationOption);
});
"""
    return HttpResponse(data, content_type='application/javascript')


# ---------------- ATTENDANCE ----------------
@csrf_exempt
def get_attendance(request):
    subject_id = request.POST.get('subject')
    session_id = request.POST.get('session')
    try:
        subject = get_object_or_404(Subject, id=subject_id)
        session = get_object_or_404(Session, id=session_id)
        attendance = Attendance.objects.filter(subject=subject, session=session)
        attendance_list = []
        for attd in attendance:
            data = {
                "id": attd.id,
                "attendance_date": str(attd.date),
                "session": attd.session.id
            }
            attendance_list.append(data)
        return JsonResponse(attendance_list, safe=False)
    except Exception as e:
        # return a tidy error JSON (don't return None)
        return JsonResponse({"error": "Invalid data or server error", "details": str(e)}, status=400)


# ---------------- DASHBOARD ----------------
def dashboard(request):
    context = {
        "page_title": "Dashboard",
        # Replace these zeros with your real queries/counts
        "total_students": 0,
        "total_staff": 0,
        "total_course": 0,
        "total_subject": 0,
        "subject_list": json.dumps([]),
        "attendance_list": json.dumps([]),
    }
    return render(request, "main_app/dashboard.html", context)


# ---------------- EVENTS API ----------------
def events_json(request):
    events = Event.objects.all()
    data = []
    for event in events:
        data.append({
            "id": event.id,
            "title": event.title,
            "start": event.start.strftime("%Y-%m-%d") if event.start else None,
            "end": event.end.strftime("%Y-%m-%d") if event.end else None,
        })
    return JsonResponse(data, safe=False)


@csrf_exempt
def add_event(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            title = data.get("title")
            start = data.get("start")
            end = data.get("end", None)

            if not title or not start:
                return JsonResponse({"status": "fail", "message": "title/start required"}, status=400)

            # Normalize dates
            start_dt = datetime.strptime(start, "%Y-%m-%d").date()
            end_dt = datetime.strptime(end, "%Y-%m-%d").date() if end else None

            Event.objects.create(title=title, start=start_dt, end=end_dt)
            return JsonResponse({"status": "success"})
        except Exception as ex:
            return JsonResponse({"status": "fail", "message": str(ex)}, status=400)
    return JsonResponse({"status": "fail", "message": "Invalid method"}, status=400)


@csrf_exempt
def delete_event(request, event_id):
    if request.method == "POST":
        try:
            event = get_object_or_404(Event, id=event_id)
            event.delete()
            return JsonResponse({"status": "success"})
        except Exception as ex:
            return JsonResponse({"status": "fail", "message": str(ex)}, status=400)
    return JsonResponse({"status": "fail", "message": "Invalid method"}, status=400)


# ---------------- UPLOAD ACADEMIC CALENDAR PDF & PARSE ----------------
# @require_POST
# def upload_academic_calendar(request):
#     """
#     Expects multipart POST with:
#       - 'year' (int)
#       - 'sem_name' (str)
#       - 'sem_start' (YYYY-MM-DD)
#       - 'sem_end' (YYYY-MM-DD)
#       - 'file' (PDF)
#     Returns JSON: { status, created, log }
#     """
#     year = request.POST.get("year")
#     sem_name = request.POST.get("sem_name")
#     sem_start = request.POST.get("sem_start")
#     sem_end = request.POST.get("sem_end")
#     uploaded_file = request.FILES.get("file")

#     if not (year and sem_name and sem_start and sem_end and uploaded_file):
#         return JsonResponse({"status": "fail", "message": "Missing fields"}, status=400)

#     try:
#         sem_start_dt = datetime.strptime(sem_start, "%Y-%m-%d").date()
#         sem_end_dt = datetime.strptime(sem_end, "%Y-%m-%d").date()
#     except ValueError:
#         return JsonResponse({"status": "fail", "message": "Invalid date format (use YYYY-MM-DD)"}, status=400)

#     # Save uploaded file record
#     ac_file = AcademicCalendarFile.objects.create(
#         year=int(year),
#         sem_name=sem_name,
#         sem_start=sem_start_dt,
#         sem_end=sem_end_dt,
#         uploaded_file=uploaded_file
#     )

#     created_count = 0
#     parse_log_lines = []

#     try:
#         # Ensure file is readable by PdfReader — this expects a local file path for default storage
#         pdf_path = ac_file.uploaded_file.path
#         reader = PdfReader(pdf_path)
#         pages_text = []
#         for page in reader.pages:
#             pages_text.append(page.extract_text() or "")

#         full_text = "\n".join(pages_text)

#         # Date patterns to search for (expand as needed)
#         date_patterns = [
#             r"\d{4}-\d{2}-\d{2}",                # 2025-09-15
#             r"\d{2}/\d{2}/\d{4}",                # 15/09/2025
#             r"\d{2}-\d{2}-\d{4}",                # 15-09-2025
#             r"\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4}"   # 5 September 2025 or 05 Sep 2025
#         ]
#         date_regex = re.compile("|".join(date_patterns))

#         for line in full_text.splitlines():
#             line = line.strip()
#             if not line:
#                 continue

#             m = date_regex.search(line)
#             if not m:
#                 continue

#             date_str = m.group(0)
#             parsed_date = None
#             for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d %b %Y", "%d %B %Y"):
#                 try:
#                     parsed_date = datetime.strptime(date_str, fmt).date()
#                     break
#                 except Exception:
#                     continue

#             if not parsed_date:
#                 parse_log_lines.append(f"UNPARSED_DATE: {date_str} in line: {line}")
#                 continue

#             # Only within semester range
#             if not (sem_start_dt <= parsed_date <= sem_end_dt):
#                 parse_log_lines.append(f"SKIP (out of sem range): {date_str} -> line: {line}")
#                 continue

#             # Title is remainder of the line after removing the date part
#             title = date_regex.sub("", line).strip(" -–:|,")
#             if not title:
#                 title = f"Academic Activity ({parsed_date.isoformat()})"

#             # Avoid duplicates
#             if not Event.objects.filter(title=title, start=parsed_date).exists():
#                 Event.objects.create(title=title, start=parsed_date)
#                 created_count += 1
#                 parse_log_lines.append(f"CREATED: {parsed_date} -> {title}")
#             else:
#                 parse_log_lines.append(f"SKIP (exists): {parsed_date} -> {title}")

#         # mark file parsed and store brief log if your model has such fields
#         try:
#             ac_file.parsed = True
#             # If your model has a parse_log field, save it; otherwise skip
#             if hasattr(ac_file, "parse_log"):
#                 ac_file.parse_log = "\n".join(parse_log_lines)
#             ac_file.save()
#         except Exception:
#             # not critical; continue
#             pass

#     except Exception as ex:
#         # store parse error if possible then return failure json
#         try:
#             if hasattr(ac_file, "parse_log"):
#                 ac_file.parse_log = f"Parse exception: {str(ex)}"
#                 ac_file.save()
#         except Exception:
#             pass
#         return JsonResponse({"status": "fail", "message": f"Parse error: {str(ex)}"}, status=500)

#     return JsonResponse({"status": "success", "created": created_count, "log": "\n".join(parse_log_lines)})
# import json
# import pandas as pd
# from datetime import datetime

# from django.http import JsonResponse
# from django.views.decorators.http import require_POST

# from .models import Event, AcademicCalendarFile


# @require_POST
# def upload_academic_calendar_excel(request):
#     """
#     Expects a multipart POST with:
#       - 'year' (int)
#       - 'sem_name' (str)
#       - 'sem_start' (YYYY-MM-DD)
#       - 'sem_end' (YYYY-MM-DD)
#       - 'file' (Excel file: .xlsx or .xls)
#     Excel must have columns: Date, Activity
#     """
#     year = request.POST.get("year")
#     sem_name = request.POST.get("sem_name")
#     sem_start = request.POST.get("sem_start")
#     sem_end = request.POST.get("sem_end")
#     uploaded_file = request.FILES.get("file")

#     if not (year and sem_name and sem_start and sem_end and uploaded_file):
#         return JsonResponse({"status": "fail", "message": "Missing fields"}, status=400)

#     try:
#         sem_start_dt = datetime.strptime(sem_start, "%Y-%m-%d").date()
#         sem_end_dt = datetime.strptime(sem_end, "%Y-%m-%d").date()
#     except ValueError:
#         return JsonResponse({"status": "fail", "message": "Invalid date format (use YYYY-MM-DD)"}, status=400)

#     # Save uploaded file record (optional, just for record-keeping)
#     ac_file = AcademicCalendarFile.objects.create(
#         year=int(year),
#         sem_name=sem_name,
#         sem_start=sem_start_dt,
#         sem_end=sem_end_dt,
#         uploaded_file=uploaded_file
#     )

#     created_count = 0
#     parse_log = []

#     try:
#         # Read Excel with pandas
#         df = pd.read_excel(ac_file.uploaded_file.path)

#         # Ensure required columns exist
#         if "Date" not in df.columns or "Activity" not in df.columns:
#             return JsonResponse({"status": "fail", "message": "Excel must have 'Date' and 'Activity' columns"}, status=400)

#         for _, row in df.iterrows():
#             raw_date = str(row["Date"]).strip()
#             activity = str(row["Activity"]).strip() if pd.notna(row["Activity"]) else None

#             if not raw_date or not activity:
#                 continue

#             parsed_date = None
#             for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y"):
#                 try:
#                     parsed_date = datetime.strptime(raw_date, fmt).date()
#                     break
#                 except Exception:
#                     continue

#             if not parsed_date:
#                 parse_log.append(f"UNPARSED_DATE: {raw_date} -> {activity}")
#                 continue

#             if not (sem_start_dt <= parsed_date <= sem_end_dt):
#                 parse_log.append(f"OUT_OF_RANGE: {parsed_date} -> {activity}")
#                 continue

#             # Avoid duplicates
#             if not Event.objects.filter(title=activity, start=parsed_date).exists():
#                 Event.objects.create(title=activity, start=parsed_date)
#                 created_count += 1
#                 parse_log.append(f"CREATED: {parsed_date} -> {activity}")
#             else:
#                 parse_log.append(f"SKIP (exists): {parsed_date} -> {activity}")

#         # Save parse log if your model has a field for it
#         try:
#             ac_file.parsed = True
#             if hasattr(ac_file, "parse_log"):
#                 ac_file.parse_log = "\n".join(parse_log)
#             ac_file.save()
#         except Exception:
#             pass

#     except Exception as ex:
#         return JsonResponse({"status": "fail", "message": f"Excel parse error: {str(ex)}"}, status=500)

#     return JsonResponse({"status": "success", "created": created_count, "log": "\n".join(parse_log)})
from openpyxl import load_workbook
from datetime import datetime
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import AcademicCalendarFile, Event


@require_POST
def upload_academic_calendar_excel(request):
    """
    Expects multipart POST with:
      - 'year' (int)
      - 'sem_name' (str)
      - 'sem_start' (YYYY-MM-DD)
      - 'sem_end' (YYYY-MM-DD)
      - 'file' (Excel: Date | Activity | Remarks | Semester)
    """
    year = request.POST.get("year")
    sem_name = request.POST.get("sem_name")
    sem_start = request.POST.get("sem_start")
    sem_end = request.POST.get("sem_end")
    uploaded_file = request.FILES.get("file")

    if not (year and sem_name and sem_start and sem_end and uploaded_file):
        return JsonResponse({"status": "fail", "message": "Missing fields"}, status=400)

    try:
        sem_start_dt = datetime.strptime(sem_start, "%Y-%m-%d").date()
        sem_end_dt = datetime.strptime(sem_end, "%Y-%m-%d").date()
    except ValueError:
        return JsonResponse(
            {"status": "fail", "message": "Invalid date format (use YYYY-MM-DD)"}, status=400
        )

    # Save uploaded file record
    ac_file = AcademicCalendarFile.objects.create(
        year=int(year),
        sem_name=sem_name,
        sem_start=sem_start_dt,
        sem_end=sem_end_dt,
        uploaded_file=uploaded_file
    )

    created_count = 0
    parse_log = []

    try:
        wb = load_workbook(ac_file.uploaded_file.path)
        ws = wb.active

        # Iterate rows, skip header row
        for idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
            row = [cell for cell in row if cell is not None]

            if len(row) < 3:
                parse_log.append(f"Row {idx}: Invalid format (needs Date, Activity, Remarks)")
                continue

            # Map columns explicitly
            date_val = row[0]
            activity = str(row[1]).strip()
            remarks = str(row[2]).strip() if len(row) >= 3 else ""
            semester = str(row[3]).strip() if len(row) >= 4 else ""

            # --- Parse date ---
            parsed_date = None
            if isinstance(date_val, datetime):
                parsed_date = date_val.date()
            else:
                for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y"):
                    try:
                        parsed_date = datetime.strptime(str(date_val).strip(), fmt).date()
                        break
                    except Exception:
                        continue

            if not parsed_date:
                parse_log.append(f"Row {idx}: Invalid date {date_val}")
                continue

            if not (sem_start_dt <= parsed_date <= sem_end_dt):
                parse_log.append(f"Row {idx}: Date {parsed_date} outside semester range")
                continue

            # --- Event title = Activity + Remarks ---
            if remarks:
                title = f"{activity} - {remarks}"
            else:
                title = activity

            # --- Avoid duplicates ---
            if not Event.objects.filter(title=title, start=parsed_date).exists():
                Event.objects.create(title=title, start=parsed_date)
                created_count += 1
                parse_log.append(f"Row {idx}: CREATED event '{title}' on {parsed_date}")
            else:
                parse_log.append(f"Row {idx}: SKIP duplicate '{title}' on {parsed_date}")

        # Mark file parsed
        ac_file.parsed = True
        if hasattr(ac_file, "parse_log"):
            ac_file.parse_log = "\n".join(parse_log)
        ac_file.save()

    except Exception as ex:
        return JsonResponse(
            {"status": "fail", "message": f"Excel parse error: {str(ex)}"}, status=500
        )

    return JsonResponse({
        "status": "success",
        "created": created_count,
        "log": "\n".join(parse_log)
    })
def save_result(request):
    if request.method == "POST":
        student_id = request.POST.get('student_list')
        subject_id = request.POST.get('subject')
        exam_type = request.POST.get('exam_type')
        marks = request.POST.get('marks')

        # Save the new result
        result = StudentResult(
            student_id=student_id,
            subject_id=subject_id,
            exam_type=exam_type,
            marks=marks
        )
        result.save()
        messages.success(request, "Result saved successfully")
        return redirect('edit_result')  # replace with your view name

def get_students(request):
    if request.method == "POST":
        subject_id = request.POST.get("subject")
        session_id = request.POST.get("session")

        if not subject_id or not session_id:
            return JsonResponse({"error": "Missing subject or session"}, status=400)

        # Filter using correct field names in your Student model
        students = Student.objects.filter(course_id=subject_id, session_id=session_id)

        student_list = [
            {"id": s.id, "name": f"{s.admin.first_name} {s.admin.last_name}"}
            for s in students
        ]
        return JsonResponse(student_list, safe=False)

    return JsonResponse({"error": "Invalid request"}, status=400)