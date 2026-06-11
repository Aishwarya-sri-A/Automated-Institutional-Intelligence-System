import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Initialize figure with ultra-high resolution
fig, ax = plt.subplots(figsize=(22, 13), dpi=300)
fig.patch.set_facecolor('white')
ax.set_xlim(0, 20)
ax.set_ylim(0, 12)
ax.axis('off')

# Main Title
ax.text(10, 11.4, "SYSTEM DESIGN DIAGRAM:\nACQUISITION, PROCESSING & UTILIZATION LAYERS", 
        ha="center", va="center", fontsize=22, fontweight='bold', color='#1e293b')

# ----------------------------------------------------
# 1. SWIMLANES (Backgrounds)
# ----------------------------------------------------
def draw_swimlane(ax, x, y, w, h, title, fill_color, line_color):
    rect = patches.Rectangle((x, y), w, h, facecolor=fill_color, edgecolor='none', alpha=0.4)
    ax.add_patch(rect)
    ax.plot([x, x+w], [y+h, y+h], color=line_color, lw=4)
    ax.text(x + w/2, y + h + 0.25, title, ha='center', va='bottom', fontsize=16, fontweight='bold', color=line_color)

draw_swimlane(ax, 0.5, 0.5, 5.0, 10.0, "Acquisition Layer", "#eff6ff", "#2563eb")  
draw_swimlane(ax, 5.8, 0.5, 9.0, 10.0, "Processing Layer", "#f0fdf4", "#16a34a")  
draw_swimlane(ax, 15.1, 0.5, 4.4, 10.0, "Utilization Layer", "#faf5ff", "#9333ea") 

# ----------------------------------------------------
# 2. HELPER FUNCTIONS
# ----------------------------------------------------
def draw_box(ax, cx, cy, w, h, text, color='#f8fafc', ec='#94a3b8', lw=2.5, fs=15, text_color='#0f172a'):
    # pad=0 ensures the box is exactly w by h, fixing all overlap bugs!
    x, y = cx - w/2, cy - h/2
    rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.1", 
                                  facecolor=color, edgecolor=ec, linewidth=lw)
    ax.add_patch(rect)
    ax.text(cx, cy, text, ha='center', va='center', fontsize=fs, fontweight='bold', color=text_color, zorder=5)

def draw_arrow(ax, x1, y1, x2, y2, text="", tx=0, ty=0, t_color="#1e293b"):
    # Drawing arrow with large, visible head
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>,head_width=0.6,head_length=0.8", lw=3, color='#475569'))
    if text:
        ax.text(tx, ty, text, ha='center', va='center', fontsize=13, fontweight='bold', 
                color=t_color, zorder=10, bbox=dict(facecolor='white', edgecolor='none', pad=2))

def draw_ortho_arrow(ax, x1, y1, x_mid, y_mid, x2, y2, text="", tx=0, ty=0, t_color="#1e293b"):
    ax.plot([x1, x_mid], [y1, y_mid], color='#475569', lw=3)
    ax.annotate("", xy=(x2, y2), xytext=(x_mid, y_mid),
                arrowprops=dict(arrowstyle="-|>,head_width=0.6,head_length=0.8", lw=3, color='#475569'))
    if text:
        ax.text(tx, ty, text, ha='center', va='center', fontsize=13, fontweight='bold', 
                color=t_color, zorder=10, bbox=dict(facecolor='white', edgecolor='none', pad=2))

# ----------------------------------------------------
# 3. DRAW NODES (Boxes with precise dimensions)
# ----------------------------------------------------
# N1
draw_box(ax, 3.0, 9.0, 3.4, 1.4, "User Input\n(Single URL / Bulk CSV)")
# N2
draw_box(ax, 3.0, 6.0, 3.4, 1.4, "Manifest Routing\nModule")
# N3
draw_box(ax, 7.8, 6.0, 3.0, 1.4, "Controlled Web\nCrawling Engine")
# N4
draw_box(ax, 7.8, 3.5, 3.0, 1.4, "DOM Parsing\nEngine")
# N5 (Gemini offset)
draw_box(ax, 11.6, 3.5, 2.8, 1.4, "Gemini Fallback\nExtraction Module", color='#fef2f2', ec='#ef4444')
# N6
draw_box(ax, 7.8, 1.2, 3.0, 1.4, "Data Cleaning &\nNormalization")
# DB
draw_box(ax, 13.9, 4.0, 1.4, 6.0, "MySQL\nDatabase\nStorage", color='#fff7ed', ec='#ea580c')
# N7 (Hybrid Engine)
draw_box(ax, 13.9, 8.8, 3.4, 1.4, "Hybrid Intelligence Engine\n(Rule-Based + Random Forest)", color='#f0fdf4', ec='#22c55e')
# N8 (Dashboard)
draw_box(ax, 17.5, 4.0, 3.2, 2.4, "Analytics Dashboard\n& Visualization", color='#ffffff', ec='#94a3b8')

# ----------------------------------------------------
# 4. ROUTE ARROWS (Precise Start/End Coordinates)
# ----------------------------------------------------
# N1 -> N2
draw_arrow(ax, 3.0, 8.3, 3.0, 6.7, text="URL & Metadata", tx=3.0, ty=7.5)
# N2 -> N3
draw_arrow(ax, 4.7, 6.0, 6.3, 6.0, text="Scrape Task", tx=5.5, ty=6.3)
# N3 -> N4
draw_arrow(ax, 7.8, 5.3, 7.8, 4.2, text="Raw HTML Data", tx=7.8, ty=4.75)
# N4 -> N6 (Success)
draw_arrow(ax, 7.8, 2.8, 7.8, 1.9, text="Structured HTML\n(Success)", tx=7.8, ty=2.35, t_color="#16a34a")
# N4 -> N5 (Failed)
draw_arrow(ax, 9.3, 3.5, 10.2, 3.5, text="If Parsing Failed", tx=9.75, ty=3.8, t_color="#dc2626")

# N5 -> N6 (Orthogonal down then left)
draw_ortho_arrow(ax, 11.6, 2.8, 11.6, 1.5, 9.3, 1.5, text="Extracted JSON", tx=10.45, ty=1.8)

# N6 -> DB
draw_arrow(ax, 9.3, 1.3, 13.2, 1.3, text="Cleaned Records", tx=11.25, ty=1.6)

# DB <-> N7
draw_arrow(ax, 13.5, 7.0, 13.5, 8.1, text="Inst.\nProfiles", tx=12.7, ty=7.55)
draw_arrow(ax, 14.3, 8.1, 14.3, 7.0, text="Maturity\nScores", tx=15.1, ty=7.55)

# DB -> N8
draw_arrow(ax, 14.6, 4.0, 15.9, 4.0, text="Live Analytics", tx=15.25, ty=4.3)

plt.tight_layout()
plt.savefig("AIIS_Swimlane_Flawless.png", bbox_inches='tight', dpi=300)
print("Saved flawlessly to AIIS_Swimlane_Flawless.png")
