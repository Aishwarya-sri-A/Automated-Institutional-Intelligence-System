import logging
import json
from django.utils import timezone
from aiis_core.models import Institution, FacultyContact, PlacementOfficer, Department

logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────────────────────
# MODULE 7: RULE-BASED INTELLIGENCE & INSTITUTIONAL CLASSIFICATION
# ─────────────────────────────────────────────────────────────

import joblib
import os

def run_intelligence_engine(institution_id, scoring_mode='rule_base'):
    """
    Hybrid Intelligence Logic:
    1. Category Detection (Engineering vs Arts)
    2. Rule-Based Weighted Scoring (Transparency Score)
    3. Hybrid Classification (Deterministic Rules OR ML Prediction)
    """
    try:
        inst = Institution.objects.get(institution_id=institution_id)
        depts = inst.departments.all()
        
        # --- PHASE 1: CATEGORY DETECTION ---
        # (Shortened for brevity but keeping same indicators)
        eng_indicators = ['cse', 'b.e', 'b.tech', 'engineering', 'ai', 'cyber']
        arts_indicators = ['b.sc', 'bca', 'arts', 'science', 'mca', 'm.sc']
        
        eng_count = 0
        arts_count = 0
        for dept in depts:
            name_lower = dept.department_name.lower()
            if any(k in name_lower for k in arts_indicators): arts_count += 1
            elif any(k in name_lower for k in eng_indicators): eng_count += 1
        
        detected_category = "Engineering" if eng_count >= arts_count else "Arts_and_Science"
        inst.category = detected_category
        
        # --- PHASE 2: TRANSPARENCY SCORING (Rule-Based Internal Weights) ---
        score_breakdown = {}
        
        # 1. Faculty transparency (Max 30)
        fac_count = inst.faculty_contacts.count()
        score_breakdown["Faculty Contacts"] = 30 if fac_count >= 10 else (20 if fac_count >= 5 else 10)
        
        # 2. Structure transparency (Max 20)
        dept_count = depts.count()
        score_breakdown["Department Structure"] = 20 if dept_count >= 5 else (10 if dept_count >= 2 else 0)

        # 3. Industry/Research cell (Max 30)
        has_po = hasattr(inst, 'placement_officer')
        key = "Placement Score" if detected_category == "Engineering" else "Research/Events Visibility"
        score_breakdown[key] = 30 if has_po else 0

        # 4. Freshness (Max 20)
        score_breakdown["Freshness Score"] = 20 # Assuming fresh for now
        
        total_score = sum(score_breakdown.values())
        inst.score = total_score
        
        # --- PHASE 3: HYBRID CLASSIFICATION ENGINE ---
        if scoring_mode == 'ml_model':
            try:
                # Load the brain from the root directory
                model_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'trained_maturity_model.joblib')
                if os.path.exists(model_path):
                    model = joblib.load(model_path)
                    prediction = model.predict([[dept_count, fac_count]])[0]
                    
                    label_map = {0: 'Low', 1: 'Medium', 2: 'High'}
                    inst.maturity = label_map.get(prediction, 'Low')
                    inst.priority = label_map.get(prediction, 'Low')
                    score_breakdown["Engine Selection"] = "Random Forest (ML)"
                else:
                    scoring_mode = 'rule_base' # Fallback
            except Exception as e:
                logger.error(f"ML Model Loading Failed: {e}")
                scoring_mode = 'rule_base'
                
        if scoring_mode == 'rule_base':
            if total_score >= 71:
                inst.maturity, inst.priority = "High", "High"
            elif total_score >= 41:
                inst.maturity, inst.priority = "Medium", "Medium"
            else:
                inst.maturity, inst.priority = "Low", "Low"
            score_breakdown["Engine Selection"] = "Fixed-Threshold Rules"

        # --- PHASE 4: FINAL PERSISTENCE ---
        inst.score_breakdown = score_breakdown 
        inst.save()
        
        logger.info(f"Intelligence Module 7: {inst.college_name} -> Mode: {scoring_mode}, Maturity: {inst.maturity}")
        return True
        
    except Exception as e:
        logger.error(f"Module 7 failed for Institution ID {institution_id}: {e}")
        return False
