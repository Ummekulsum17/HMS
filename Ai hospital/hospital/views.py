from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .models import Doctor, Patient
from django.http import JsonResponse

# ==================== HOME VIEW ====================
def home(request):
    """
    Home page view
    """
    return render(request, 'hospital/home.html')

# ==================== ADMIN DOCTOR PATIENT REGISTRATION VIEWS ====================

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, 'Logged in successfully.')
            return redirect('home')
        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'hospital/login.html')


def logout_view(request):
    logout(request)
    messages.success(request, 'Logged out successfully.')
    return redirect('home')


def admin_register(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')

        if not username:
            messages.error(request, 'Username is required.')
        elif password1 != password2:
            messages.error(request, 'Passwords do not match.')
        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
        else:
            user = User.objects.create_user(username=username, email=email, password=password1)
            user.first_name = first_name
            user.last_name = last_name
            user.is_staff = True
            user.save()
            messages.success(request, 'Admin registered successfully.')
            return redirect('home')

    return render(request, 'hospital/admin_register.html')


def doctor_register(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        specialization = request.POST.get('specialization', '').strip()
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')

        if not username:
            messages.error(request, 'Username is required.')
        elif password1 != password2:
            messages.error(request, 'Passwords do not match.')
        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
        else:
            user = User.objects.create_user(username=username, email=email, password=password1)
            user.first_name = first_name
            user.last_name = last_name
            user.save()
            Doctor.objects.create(user=user, specialization=specialization)
            messages.success(request, 'Doctor registered successfully.')
            return redirect('home')

    return render(request, 'hospital/doctor_register.html')


def patient_register(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        age = request.POST.get('age', '').strip()
        blood_group = request.POST.get('blood_group', '').strip()
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')

        if not username:
            messages.error(request, 'Username is required.')
        elif password1 != password2:
            messages.error(request, 'Passwords do not match.')
        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
        else:
            user = User.objects.create_user(username=username, email=email, password=password1)
            user.first_name = first_name
            user.last_name = last_name
            user.save()
            age_int = int(age) if age.isdigit() else 0
            Patient.objects.create(user=user, age=age_int, blood_group=blood_group)
            messages.success(request, 'Patient registered successfully.')
            return redirect('home')

    return render(request, 'hospital/patient_register.html')


@login_required(login_url='login')
def doctor_list(request):
    doctors = Doctor.objects.select_related('user').all()
    return render(request, 'hospital/doctor_list.html', {'doctors': doctors})


@login_required(login_url='login')
def doctor_toggle_availability(request, doctor_id):
    if not request.user.is_staff:
        messages.error(request, 'Access denied: admin only')
        return redirect('doctor_list')

    doctor = Doctor.objects.filter(id=doctor_id).first()
    if doctor is None:
        messages.error(request, 'Doctor not found.')
        return redirect('doctor_list')

    doctor.is_available = not doctor.is_available
    doctor.save()
    messages.success(request, f"Doctor {doctor.user.username} availability set to {doctor.is_available}.")
    return redirect('doctor_list')


@login_required(login_url='login')
def patient_list(request):
    patients = Patient.objects.select_related('user').all()
    return render(request, 'hospital/patient_list.html', {'patients': patients})


@login_required(login_url='login')
def admin_dashboard(request):
    if not request.user.is_staff:
        messages.error(request, 'Access denied: admin only')
        return redirect('home')

    total_doctors = Doctor.objects.count()
    total_patients = Patient.objects.count()
    available_doctors = Doctor.objects.filter(is_available=True).count()

    return render(request, 'hospital/admin_dashboard.html', {
        'total_doctors': total_doctors,
        'total_patients': total_patients,
        'available_doctors': available_doctors,
    })


@login_required(login_url='login')
def admin_report(request):
    if not request.user.is_staff:
        messages.error(request, 'Access denied: admin only')
        return redirect('home')

    total_doctors = Doctor.objects.count()
    total_patients = Patient.objects.count()
    available_doctors = Doctor.objects.filter(is_available=True).count()
    doctors = Doctor.objects.select_related('user').all()
    patients = Patient.objects.select_related('user').all()

    return render(request, 'hospital/admin_report.html', {
        'total_doctors': total_doctors,
        'total_patients': total_patients,
        'available_doctors': available_doctors,
        'doctors': doctors,
        'patients': patients,
    })


# ==================== AI CHECKER VIEW ====================
@login_required(login_url='login')
def ai_checker(request):
    """
    AI Symptom Checker - Disease Prediction and Medicine Recommendation
    """
    result = None
    
    if request.method == 'POST':
        symptoms = request.POST.get('symptoms', '').lower()
        result = analyze_symptoms(symptoms)
    
    return render(request, 'hospital/ai_checker.html', {'result': result})

# ==================== SYMPTOM ANALYSIS FUNCTION ====================
def analyze_symptoms(symptoms_text):
    """
    Analyzes symptoms and returns possible disease and treatment
    """
    # Disease database with symptoms and treatments
    diseases_db = {
        'common_cold': {
            'keywords': ['cough', 'runny nose', 'sneezing', 'sore throat', 'mild fever', 'congestion', 'cold'],
            'disease': 'Common Cold',
            'medicine': [
                'Paracetamol 500mg - 1 tablet every 6 hours',
                'Cetrizine 10mg - 1 tablet at night',
                'Vitamin C supplements - 1000mg daily',
                'Warm saline gargle 3 times a day',
                'Steam inhalation twice daily'
            ],
            'precautions': [
                'Rest adequately for 7-10 days',
                'Drink plenty of warm fluids',
                'Avoid cold beverages and ice cream',
                'Keep yourself warm',
                'Avoid close contact with others'
            ],
            'severity': 'Low',
            'department': 'General Physician'
        },
        'flu': {
            'keywords': ['high fever', 'body ache', 'fatigue', 'dry cough', 'headache', 'chills', 'muscle pain', 'flu'],
            'disease': 'Influenza (Flu)',
            'medicine': [
                'Oseltamivir (Tamiflu) 75mg - twice daily for 5 days',
                'Paracetamol 650mg - every 6 hours for fever',
                'Adequate rest and sleep',
                'Drink warm fluids and soups',
                'Honey and ginger tea'
            ],
            'precautions': [
                'Rest completely for at least 1 week',
                'Isolate to prevent spread to family',
                'Stay hydrated with ORS solution',
                'Monitor temperature regularly',
                'Seek help if fever persists beyond 3 days'
            ],
            'severity': 'Medium',
            'department': 'General Physician'
        },
        'migraine': {
            'keywords': ['severe headache', 'nausea', 'sensitivity to light', 'throbbing pain', 'vision problems', 'aura'],
            'disease': 'Migraine',
            'medicine': [
                'Sumatriptan 50mg - as prescribed by doctor',
                'Ibuprofen 400mg - every 8 hours',
                'Rest in dark, quiet room',
                'Cold compress on forehead',
                'Peppermint oil for temples'
            ],
            'precautions': [
                'Avoid bright lights and loud sounds',
                'Reduce stress through relaxation techniques',
                'Maintain regular sleep schedule',
                'Avoid trigger foods (chocolate, cheese, caffeine, alcohol)',
                'Keep a headache diary'
            ],
            'severity': 'Medium',
            'department': 'Neurologist'
        },
        'food_poisoning': {
            'keywords': ['vomiting', 'diarrhea', 'stomach pain', 'nausea', 'fever', 'weakness', 'food poisoning'],
            'disease': 'Food Poisoning',
            'medicine': [
                'ORS (Oral Rehydration Solution) - drink frequently',
                'Zinc supplements - 20mg daily for 14 days',
                'Probiotics - Lactobacillus twice daily',
                'Light diet (rice, banana, toast, curd)',
                'Avoid solid foods for first 24 hours'
            ],
            'precautions': [
                'Stay hydrated to prevent dehydration',
                'Avoid solid foods initially',
                'Rest completely',
                'Seek medical help if symptoms persist beyond 24 hours',
                'Monitor for signs of severe dehydration'
            ],
            'severity': 'Medium',
            'department': 'Gastroenterologist'
        },
        'allergy': {
            'keywords': ['itching', 'rash', 'sneezing', 'watery eyes', 'hives', 'swelling', 'allergy'],
            'disease': 'Allergic Reaction',
            'medicine': [
                'Cetrizine 10mg - once daily',
                'Loratadine 10mg - once daily',
                'Hydrocortisone 1% cream for skin rash',
                'Cold compress for itching',
                'Avoid known allergens'
            ],
            'precautions': [
                'Identify and avoid allergens',
                'Keep antihistamines readily available',
                'Wear medical alert bracelet if severe allergies',
                'Keep epinephrine auto-injector if prescribed',
                'Consult allergist for testing'
            ],
            'severity': 'Low',
            'department': 'Allergist'
        },
        'gastric_issues': {
            'keywords': ['stomach pain', 'acidity', 'bloating', 'gas', 'heartburn', 'indigestion', 'gastric'],
            'disease': 'Gastric / Acid Reflux',
            'medicine': [
                'Omeprazole 20mg - empty stomach in morning',
                'Pantoprazole 40mg - before breakfast',
                'Antacid syrup - after meals',
                'Digestive enzymes - before meals',
                'Probiotics daily'
            ],
            'precautions': [
                'Avoid spicy and fried foods',
                'Eat small frequent meals',
                'Do not lie down immediately after eating',
                'Avoid caffeine and alcohol',
                'Maintain healthy weight'
            ],
            'severity': 'Low',
            'department': 'Gastroenterologist'
        },
        'dengue': {
            'keywords': ['high fever', 'severe headache', 'pain behind eyes', 'joint pain', 'rash', 'mild bleeding', 'dengue'],
            'disease': 'Dengue Fever',
            'medicine': [
                'Paracetamol ONLY (NO Aspirin/Ibuprofen)',
                'Papaya leaf extract juice - 30ml twice daily',
                'Plenty of fluids and ORS',
                'Coconut water - 2-3 glasses daily',
                'Complete bed rest'
            ],
            'precautions': [
                'Immediate medical consultation required',
                'Monitor platelet count daily',
                'Stay hydrated constantly',
                'Use mosquito nets and repellents',
                'Watch for warning signs (bleeding, severe pain)'
            ],
            'severity': 'High',
            'department': 'General Physician'
        },
        'malaria': {
            'keywords': ['high fever', 'sweating', 'chills', 'headache', 'nausea', 'vomiting', 'malaria'],
            'disease': 'Malaria',
            'medicine': [
                'ACT (Artemisinin-based Combination Therapy) - as prescribed',
                'Consult doctor for proper diagnosis',
                'Blood test (RDT/PCR) required',
                'Complete full course of treatment',
                'Follow-up blood test after treatment'
            ],
            'precautions': [
                'Immediate medical attention required',
                'Use mosquito repellent containing DEET',
                'Sleep under mosquito nets',
                'Eliminate standing water around home',
                'Wear long sleeves and pants'
            ],
            'severity': 'High',
            'department': 'General Physician'
        },
        'typhoid': {
            'keywords': ['prolonged fever', 'weakness', 'stomach pain', 'headache', 'loss of appetite', 'rose spots', 'typhoid'],
            'disease': 'Typhoid Fever',
            'medicine': [
                'Antibiotics (Ciprofloxacin or Azithromycin) - as prescribed',
                'Complete bed rest',
                'Soft, easy-to-digest diet',
                'Plenty of fluids',
                'Vitamin supplements'
            ],
            'precautions': [
                'Medical consultation required immediately',
                'Complete full course of antibiotics (14 days)',
                'Maintain strict hygiene',
                'Avoid contaminated food and water',
                'Get vaccinated for typhoid'
            ],
            'severity': 'High',
            'department': 'General Physician'
        },
        'covid19': {
            'keywords': ['fever', 'dry cough', 'loss of taste', 'loss of smell', 'shortness of breath', 'fatigue', 'covid'],
            'disease': 'COVID-19 (Suspected)',
            'medicine': [
                'Isolate immediately in separate room',
                'Paracetamol 650mg for fever',
                'Steam inhalation twice daily',
                'Gargle with warm saline 3 times daily',
                'Vitamin C 1000mg and Zinc 50mg daily',
                'Monitor oxygen levels (SpO2) every 4 hours'
            ],
            'precautions': [
                'Get RT-PCR test immediately',
                'Self-isolate for at least 10 days',
                'Monitor oxygen levels - seek help if below 94%',
                'Wear mask even at home',
                'Maintain distance from family members'
            ],
            'severity': 'High',
            'department': 'General Physician'
        },
        'asthma': {
            'keywords': ['wheezing', 'shortness of breath', 'chest tightness', 'coughing', 'difficulty breathing', 'asthma'],
            'disease': 'Asthma Attack',
            'medicine': [
                'Inhaler (Salbutamol) - 2 puffs every 4 hours',
                'Budesonide inhaler - as prescribed',
                'Consult pulmonologist immediately',
                'Avoid triggers and allergens',
                'Keep rescue inhaler always handy'
            ],
            'precautions': [
                'Keep rescue inhaler with you at all times',
                'Avoid smoke, dust, and pollution',
                'Identify and avoid personal triggers',
                'Get flu and pneumonia vaccines',
                'Regular follow-up with pulmonologist'
            ],
            'severity': 'High',
            'department': 'Pulmonologist'
        },
        'back_pain': {
            'keywords': ['back pain', 'muscle pain', 'stiffness', 'difficulty moving', 'muscle spasms', 'lower back pain'],
            'disease': 'Back Pain / Muscle Strain',
            'medicine': [
                'Ibuprofen 400mg - twice daily',
                'Muscle relaxant (Cyclobenzaprine) - as prescribed',
                'Hot/cold compress alternately',
                'Gentle stretching exercises',
                'Topical pain relief gel'
            ],
            'precautions': [
                'Maintain proper posture while sitting',
                'Avoid heavy lifting',
                'Use ergonomic chair and mattress',
                'Exercise regularly to strengthen back',
                'Apply heat pad for 15 minutes'
            ],
            'severity': 'Low',
            'department': 'Orthopedist'
        },
        'eye_infection': {
            'keywords': ['red eyes', 'itching', 'discharge', 'pain in eyes', 'blurred vision', 'swelling', 'eye infection'],
            'disease': 'Eye Infection (Conjunctivitis)',
            'medicine': [
                'Antibiotic eye drops (Moxifloxacin) - as prescribed',
                'Antihistamine eye drops for itching',
                'Cold compress for swelling',
                'Avoid touching or rubbing eyes',
                'Wash hands frequently'
            ],
            'precautions': [
                'Do not share towels or pillows',
                'Avoid wearing contact lenses',
                'Consult ophthalmologist immediately',
                'Keep eyes clean with sterile water',
                'Avoid swimming pools'
            ],
            'severity': 'Low',
            'department': 'Ophthalmologist'
        },
        'ear_infection': {
            'keywords': ['ear pain', 'discharge from ear', 'hearing loss', 'itching', 'dizziness', 'ear infection'],
            'disease': 'Ear Infection',
            'medicine': [
                'Antibiotic ear drops (Ofloxacin)',
                'Pain relievers (Paracetamol)',
                'Warm olive oil drops',
                'Warm compress on ear',
                'Keep ear dry'
            ],
            'precautions': [
                'Avoid inserting objects in ear',
                'Keep ears dry while bathing',
                'Consult ENT specialist',
                'Complete antibiotic course',
                'Avoid swimming until healed'
            ],
            'severity': 'Medium',
            'department': 'ENT Specialist'
        },
        'skin_infection': {
            'keywords': ['skin rash', 'redness', 'itching', 'blisters', 'swelling', 'pain', 'skin infection'],
            'disease': 'Skin Infection',
            'medicine': [
                'Antibiotic cream (Mupirocin 2%)',
                'Antihistamine for itching',
                'Keep area clean and dry',
                'Avoid scratching',
                'Warm compress'
            ],
            'precautions': [
                'Maintain good personal hygiene',
                'Do not share personal items',
                'Consult dermatologist',
                'Complete prescribed treatment',
                'Wash clothes in hot water'
            ],
            'severity': 'Low',
            'department': 'Dermatologist'
        },
        'thyroid': {
            'keywords': ['weight gain', 'fatigue', 'cold sensitivity', 'dry skin', 'hair loss', 'thyroid'],
            'disease': 'Thyroid Disorder (Hypothyroidism)',
            'medicine': [
                'Levothyroxine 50-100mcg - empty stomach in morning',
                'Regular thyroid function tests',
                'Consult endocrinologist',
                'Balanced diet with iodine',
                'Regular exercise'
            ],
            'precautions': [
                'Regular blood tests every 6 months',
                'Take medication on empty stomach',
                'Avoid certain foods (cabbage, broccoli)',
                'Manage stress levels',
                'Adequate sleep (7-8 hours)'
            ],
            'severity': 'Medium',
            'department': 'Endocrinologist'
        },
        'diabetes': {
            'keywords': ['frequent urination', 'increased thirst', 'weight loss', 'fatigue', 'blurred vision', 'diabetes'],
            'disease': 'Diabetes (Suspected)',
            'medicine': [
                'Consult doctor for blood sugar tests',
                'Metformin 500mg - as prescribed',
                'Regular blood glucose monitoring',
                'Balanced diet with low sugar',
                'Regular exercise'
            ],
            'precautions': [
                'Immediate blood sugar test required',
                'Reduce sugar and carbohydrate intake',
                'Exercise regularly (30 minutes daily)',
                'Monitor blood pressure',
                'Regular check-ups with endocrinologist'
            ],
            'severity': 'High',
            'department': 'Endocrinologist'
        },
        'hypertension': {
            'keywords': ['high blood pressure', 'headache', 'dizziness', 'chest pain', 'shortness of breath', 'hypertension'],
            'disease': 'Hypertension (High Blood Pressure)',
            'medicine': [
                'Consult doctor for diagnosis',
                'Amlodipine 5mg - as prescribed',
                'Regular blood pressure monitoring',
                'Low salt diet',
                'Regular exercise'
            ],
            'precautions': [
                'Reduce salt intake significantly',
                'Avoid stress and practice relaxation',
                'Regular exercise (walking, swimming)',
                'Avoid alcohol and smoking',
                'Regular BP check-ups'
            ],
            'severity': 'High',
            'department': 'Cardiologist'
        },
        'anxiety': {
            'keywords': ['anxiety', 'nervousness', 'restlessness', 'rapid heartbeat', 'panic', 'worry'],
            'disease': 'Anxiety Disorder',
            'medicine': [
                'Consult psychiatrist for evaluation',
                'Deep breathing exercises',
                'Meditation and mindfulness',
                'Regular physical exercise',
                'Adequate sleep'
            ],
            'precautions': [
                'Practice relaxation techniques',
                'Limit caffeine and alcohol',
                'Talk to someone you trust',
                'Seek professional help',
                'Join support groups'
            ],
            'severity': 'Medium',
            'department': 'Psychiatrist'
        }
    }
    
    # Analyze symptoms and find matching disease
    matched_disease = None
    max_matches = 0
    
    for disease_key, disease_info in diseases_db.items():
        matches = 0
        for keyword in disease_info['keywords']:
            if keyword in symptoms_text:
                matches += 1
        
        if matches > max_matches:
            max_matches = matches
            matched_disease = disease_key
    
    # Return result
    if matched_disease and max_matches >= 2:
        disease_data = diseases_db[matched_disease]
        return {
            'disease': disease_data['disease'],
            'medicine': disease_data['medicine'],
            'precautions': disease_data['precautions'],
            'severity': disease_data['severity'],
            'department': disease_data['department'],
            'confidence': min(max_matches * 20, 95)
        }
    else:
        return {
            'disease': 'Unknown',
            'medicine': ['Consult a doctor for proper diagnosis'],
            'precautions': [
                'Monitor your symptoms carefully',
                'Rest and stay hydrated',
                'Note down all symptoms and their duration',
                'Seek medical attention if symptoms worsen'
            ],
            'severity': 'Unknown',
            'department': 'General Physician',
            'confidence': 0
        }