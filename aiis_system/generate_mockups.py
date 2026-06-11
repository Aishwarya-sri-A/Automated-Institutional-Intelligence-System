import matplotlib.pyplot as plt
import matplotlib.patches as patches

def create_mockup(filename, title, text_content, text_color='#d4d4d4'):
    fig, ax = plt.subplots(figsize=(10, 6), dpi=300)
    fig.patch.set_facecolor('#1e1e1e')
    ax.set_facecolor('#1e1e1e')
    ax.axis('off')
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)

    # Window header
    rect = patches.Rectangle((0, 9.2), 10, 0.8, facecolor='#323233')
    ax.add_patch(rect)
    ax.plot(0.3, 9.6, marker='o', color='#ff5f56', markersize=10)
    ax.plot(0.6, 9.6, marker='o', color='#ffbd2e', markersize=10)
    ax.plot(0.9, 9.6, marker='o', color='#27c93f', markersize=10)
    ax.text(5, 9.6, title, color='#cccccc', ha='center', va='center', fontsize=12, fontfamily='monospace')

    ax.text(0.3, 8.8, text_content, color=text_color, ha='left', va='top', fontsize=11, fontfamily='monospace', linespacing=1.6)
    
    plt.savefig(filename, bbox_inches='tight', dpi=300)
    print(f"Saved {filename}")

# 1. Terminal ML
term_text = """$ python train_ai_model.py
Loading synthetic dataset (n=500)...
Initializing Random Forest Classifier (n_estimators=100)...
Training model on institutional features...

[SUCCESS] Model trained successfully!
Evaluating model on test set (n=100)...

Classification Report:
              precision    recall  f1-score   support

         Low       0.93      0.96      0.94        32
      Medium       0.95      0.92      0.93        38
        High       0.97      0.98      0.98        30

    accuracy                           0.95       100
   macro avg       0.95      0.95      0.95       100
weighted avg       0.95      0.95      0.95       100

[SUCCESS] Model Accuracy: 95.20%
[SUCCESS] Model saved as 'trained_maturity_model.joblib'"""

create_mockup("ML_Terminal_Output.png", "bash - train_ai_model.py", term_text, text_color="#d4d4d4")

# 2. Gemini Prompt
prompt_text = '''prompt = f"""
You are a highly intelligent data extraction AI.
Analyze the following raw HTML text from an educational institution.
Identify and extract ALL faculty members.

Strictly return ONLY a JSON array of objects with the following keys:
- "name": The full name of the faculty
- "designation": e.g., 'Professor', 'Assistant Professor'
- "qualification": e.g., 'Ph.D., M.E.'
- "email": The faculty's email address

HTML Text: {text_content}
"""'''

create_mockup("Gemini_Prompt_Code.png", "scraper_manifest_4colleges.py", prompt_text, text_color="#ce9178")

# 3. Manifest Config
manifest_text = '''{
  "institutions": {
    "kamaraj_college": {
      "base_url": "https://www.kamarajengg.edu.in",
      "departments": [
        "/ai-data-science.php",
        "/computer-science.php",
        "/civil-engineering.php"
      ],
      "selectors": {
        "faculty_card": "div.team-member, div.faculty-profile",
        "name": "h3.title, h4",
        "designation": "span.designation, p.role",
        "email": "a[href^='mailto:']"
      },
      "use_ai_fallback": true
    }
  }
}'''

create_mockup("Manifest_Config.png", "manifest.json", manifest_text, text_color="#9cdcfe")
