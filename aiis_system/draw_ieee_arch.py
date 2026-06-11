import matplotlib.pyplot as plt
import matplotlib.patches as patches

fig = plt.figure(figsize=(16, 12), dpi=300)
fig.patch.set_facecolor('white')

# Setup Grid
from matplotlib.gridspec import GridSpec
gs = GridSpec(2, 2, height_ratios=[1.2, 1])

ax_a = fig.add_subplot(gs[0, :])
ax_b = fig.add_subplot(gs[1, 0])
ax_c = fig.add_subplot(gs[1, 1])

for ax in [ax_a, ax_b, ax_c]:
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.axis('off')

# Helper functions
def draw_box(ax, x, y, w, h, text, color='#ffffff', ec='black', ls='-', lw=1.5, fs=10, boxstyle="round,pad=0.1", text_color='black'):
    rect = patches.FancyBboxPatch((x, y), w, h, boxstyle=boxstyle, 
                                  facecolor=color, edgecolor=ec, linewidth=lw, linestyle=ls)
    ax.add_patch(rect)
    ax.text(x+w/2, y+h/2, text, ha='center', va='center', fontsize=fs, fontweight='bold', color=text_color)

def draw_arrow(ax, x1, y1, x2, y2, text=""):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="->", lw=2, color='black'))
    if text:
        ax.text((x1+x2)/2, (y1+y2)/2 + 0.2, text, ha='center', va='center', fontsize=9, fontweight='bold', color='#c0392b')

def draw_dashed_enclosure(ax, x, y, w, h, text):
    rect = patches.Rectangle((x, y), w, h, facecolor='none', edgecolor='black', linestyle='--', linewidth=1.5)
    ax.add_patch(rect)
    ax.text(x + w/2, y + h - 0.2, text, ha='center', va='top', fontsize=11, fontweight='bold', style='italic')


# ==========================================
# Panel (a): Overall System Workflow
# ==========================================
ax_a.text(5, -0.3, "(a) AIIS Main Data Extraction & Processing Pipeline", ha="center", fontsize=14, fontweight='bold')

# Web Sources Box
draw_dashed_enclosure(ax_a, 0.2, 1.5, 2.0, 3.0, "Web Sources")
draw_box(ax_a, 0.4, 3.2, 1.6, 0.6, "Complex\nInstitutions", '#f0f4f8')
draw_box(ax_a, 0.4, 2.0, 1.6, 0.6, "Standard\nInstitutions", '#f0f4f8')

# Routing
draw_arrow(ax_a, 2.2, 3.5, 3.0, 3.5)
draw_arrow(ax_a, 2.2, 2.3, 3.0, 2.3)

draw_dashed_enclosure(ax_a, 3.0, 1.5, 2.5, 3.0, "Crawling Layer")
draw_box(ax_a, 3.2, 3.2, 2.1, 0.6, "Manifest Crawler\n(Targeted Engine)", '#e2e8f0')
draw_box(ax_a, 3.2, 2.0, 2.1, 0.6, "Generic Crawler\n(Broad Scale)", '#e2e8f0')

# Extraction Layer
draw_arrow(ax_a, 5.5, 3.5, 6.0, 3.5)
draw_arrow(ax_a, 5.5, 2.3, 6.0, 2.3)

draw_dashed_enclosure(ax_a, 6.0, 1.5, 3.8, 3.0, "Extraction & Normalization")
draw_box(ax_a, 6.2, 3.2, 1.5, 0.6, "DOM Parsing\n(BeautifulSoup)", '#ebf8ff', ec='#3182ce')
draw_box(ax_a, 8.0, 3.2, 1.5, 0.6, "AI Fallback\n(Gemini API)", '#fff5f5', ec='#e53e3e')

draw_arrow(ax_a, 6.95, 3.5, 8.0, 3.5, "Failed")
draw_arrow(ax_a, 6.95, 3.2, 6.95, 2.6)
draw_arrow(ax_a, 8.75, 3.2, 8.75, 2.6)

draw_box(ax_a, 6.2, 2.0, 3.3, 0.6, "Data Cleaning & Deduplication", '#fefcbf', ec='#d69e2e')

# Final DB Arrow
draw_arrow(ax_a, 9.8, 2.3, 10.5, 2.3) # Leads out


# ==========================================
# Panel (b): AI Fallback Extraction Mechanism
# ==========================================
ax_b.text(5, -0.3, "(b) Structure of Gemini-Powered Fallback Mechanism", ha="center", fontsize=14, fontweight='bold')

draw_dashed_enclosure(ax_b, 0.5, 1.0, 9.0, 3.5, "Generative AI Parsing Module")
draw_box(ax_b, 1.0, 2.0, 2.0, 1.5, "Unstructured\nHTML DOM\n(Messy Text)", '#e2e8f0')

draw_arrow(ax_b, 3.0, 2.75, 4.0, 2.75)

draw_box(ax_b, 4.0, 2.0, 2.5, 1.5, "Prompt Engineering\n+\nGenerative LLM\n(Gemini API)", '#ebf8ff', ec='#3182ce', lw=2)

draw_arrow(ax_b, 6.5, 2.75, 7.5, 2.75)

draw_box(ax_b, 7.5, 2.0, 1.5, 1.5, "Structured\nJSON Output\n{name, email}", '#e6fffa', ec='#38b2ac', lw=2)

# ==========================================
# Panel (c): Hybrid Intelligence Engine
# ==========================================
ax_c.text(5, -0.3, "(c) Hybrid Digital Maturity Scoring Network", ha="center", fontsize=14, fontweight='bold')

draw_dashed_enclosure(ax_c, 0.5, 1.0, 9.0, 3.5, "Intelligence Evaluation Framework")

draw_box(ax_c, 1.0, 2.0, 1.5, 1.5, "MySQL\nDatabase", '#fefcbf', ec='#d69e2e', boxstyle='round,pad=0.1')

draw_arrow(ax_c, 2.5, 2.75, 3.5, 3.5)
draw_arrow(ax_c, 2.5, 2.75, 3.5, 2.0)

draw_box(ax_c, 3.5, 3.0, 2.5, 1.0, "Rule-Based Engine\n∑(w_i * f_i)", '#f0f4f8')
draw_box(ax_c, 3.5, 1.5, 2.5, 1.0, "Random Forest Classifier\n(ML Prediction)", '#ebf8ff', ec='#3182ce', lw=2)

draw_arrow(ax_c, 6.0, 3.5, 7.0, 2.75)
draw_arrow(ax_c, 6.0, 2.0, 7.0, 2.75)

draw_box(ax_c, 7.0, 2.25, 2.0, 1.0, "Digital Maturity\nClassification\n[Low, Med, High]", '#e6fffa', ec='#38b2ac', lw=2)


plt.tight_layout()
plt.subplots_adjust(hspace=0.4)
plt.savefig("AIIS_Architecture_Diagram.png", bbox_inches='tight', dpi=300)
print("Saved perfectly to AIIS_Architecture_Diagram.png")
