import os
import django
import sys

# Setup Django Environment so we can use its MySQL Database natively!
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'aiis_system.settings')
django.setup()

import pandas as pd
from aiis_core.models import Institution
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix
import seaborn as sns
import matplotlib.pyplot as plt

# 1. Load actual data using Django ORM (Works perfectly with your MySQL Setup!)
data = []
for inst in Institution.objects.exclude(maturity__isnull=True):
    # Convert 'High/Medium/Low' into numbers for AI Math
    if inst.maturity == 'High':
        label = 2
    elif inst.maturity == 'Medium':
        label = 1
    else:
        label = 0
        
    data.append({
        'dept_count': inst.departments.count(),
        'faculty_count': inst.faculty_contacts.count(),
        'target_label': label
    })

df = pd.DataFrame(data)

# Prevent crashing if database is too small right now
if len(df) >= 2:
    # 2. Split into Features (X) and Target (y)
    X = df[['dept_count', 'faculty_count']] # What the AI looks at
    y = df['target_label']                  # What the AI predicts

    # 3. Train the AI Model
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)
    model = RandomForestClassifier()
    model.fit(X_train, y_train)

    # 4. Save the AI Model for Use in the Dashboard
    import joblib
    joblib.dump(model, 'trained_maturity_model.joblib')
    print("[SUCCESS] Model saved as 'trained_maturity_model.joblib'")

    # 5. Generate Accuracy Score
    predictions = model.predict(X_test)
    acc = accuracy_score(y_test, predictions)
    print(f"[SUCCESS] AI Training Complete! Model Accuracy: {acc * 100:.2f}%")

    # 6. Draw the Confusion Matrix Graph for PPT/Paper
    cm = confusion_matrix(y_test, predictions)
    sns.heatmap(cm, annot=True, cmap="YlGnBu", fmt="d")
    plt.title(f"AI Maturity Prediction Accuracy ({acc * 100:.1f}%)")
    plt.xlabel("Predicted (0:Low, 1:Med, 2:High)")
    plt.ylabel("Actual Maturity")
    
    # Save graph as a picture
    plt.savefig('ai_accuracy_graph.png')
    print("[SUCCESS] Saved 'ai_accuracy_graph.png' for your presentation!")
else:
    print(f"[WARNING] You only have {len(df)} scraped colleges in the database.")
    print("Please use the dashboard to Re-Scrape at least 10 colleges before training the ML Classifier!")
